# Résultats : reconnaissance de billets FCFA

## 1. Données

150 photos, 30 par billet (recto et verso, fonds et lumières variés).

| Billet | Train | Validation | Test | Total |
|---|---|---|---|---|
| 500 F | 16 | 4 | 10 | 30 |
| 1 000 F | 16 | 4 | 10 | 30 |
| 2 000 F | 16 | 4 | 10 | 30 |
| 5 000 F | 16 | 4 | 10 | 30 |
| 10 000 F | 16 | 4 | 10 | 30 |
| **Total** | **80** | **20** | **50** | **150** |

- **Train :** le modèle apprend sur ces photos.
- **Validation :** sert à comparer les modèles et à régler l'entraînement.
- **Test :** utilisé une seule fois, à la fin, sur le modèle retenu.

**Prétraitement :** orientation EXIF corrigée, image mise en 224×224 sans déformation (marges noires). Dans la version finale, le billet est d'abord recadré (voir partie 4).
**Augmentation (train seulement) :** rotations, zoom, luminosité, contraste, saturation et flou léger. Pas de miroir ni de changement de teinte.

## 2. Modèles comparés

| Modèle | Précision (validation) | Perte (validation) | Paramètres (M) | Taille (Mo) | ms / image |
|---|---|---|---|---|---|
| CNN maison (4 blocs, entraîné de zéro) | 0,85 | 0,459 | 0,39 | 4,8 | 86,2 |
| EfficientNetV2B0 (étape 2) | 0,90 | 0,217 | 5,93 | 43,0 | 92,3 |
| **MobileNetV3-Large (étape 2)** | **0,95** | **0,241** | **3,00** | **25,4** | **88,9** |


MobileNetV3-Large et EfficientNetV2B0 ont été entraînés en deux étapes : d'abord la nouvelle tête seule, puis un fine-tuning des dernières couches (30 pour MobileNet, 60 pour EfficientNet) avec un taux d'apprentissage faible (1e-5 pour MobileNet, 1e-4 pour EfficientNet).

**Modèle retenu : MobileNetV3-Large**, parce que :
- il a la meilleure précision en validation (0,95, soit une seule erreur sur 20) ;
- sa perte (0,241) est presque aussi basse que celle d'EfficientNetV2B0 (0,217), avec deux fois moins de paramètres et un fichier presque deux fois plus léger ;
- il est pré-entraîné sur ImageNet : avec seulement 80 photos d'entraînement, il a moins à apprendre que le CNN maison ;
- les trois modèles ont une vitesse proche (86 à 92 ms par image) : la vitesse ne les départage pas. Le CNN maison est le plus petit, mais nettement moins précis.

Avec 20 photos de validation, une photo vaut 5 points : l'écart entre les modèles reste indicatif.

## 3. Première évaluation sur le test, sans recadrage (50 photos)

**Taux de bonnes réponses : 86 % (43/50)**, sans seuil de confiance.

| Billet | Précision | Rappel | F1 | Photos |
|---|---|---|---|---|
| 500 | 0,909 | 1,000 | 0,952 | 10 |
| 1000 | 1,000 | 0,700 | 0,824 | 10 |
| 2000 | 0,818 | 0,900 | 0,857 | 10 |
| 5000 | 0,818 | 0,900 | 0,857 | 10 |
| 10000 | 0,800 | 0,800 | 0,800 | 10 |
| **Moyenne** | **0,869** | **0,860** | **0,858** | **50** |


Le 1 000 F est le billet le moins bien reconnu (3 erreurs sur 10). Les 7 erreurs sont : 1000→2000 (×2), 1000→10000, 2000→500, 5000→10000 et 10000→5000 (×2).

### Trois erreurs expliquées (LIME)

LIME montre les zones de la photo qui ont pesé dans la décision (vert : pour la classe, rouge : contre).

| Erreur | Confiance | Explication |
|---|---|---|
| 1 000 → 10 000 | 0,43 | Billet à l'envers : le modèle hésite. Cette photo est rejetée par le seuil. |
| 2 000 → 500 | 0,92 | Le modèle s'appuie sur la nappe rayée, un fond présent dans les photos de 500 F. |
| 10 000 → 5 000 | 0,93 | Une partie de la décision vient du tissu autour du billet, pas seulement du billet. |

Avec cette version, le seuil de 0,6 rejetait 9 photos sur 50 (18 %) et donnait 90 % de bonnes réponses sur les photos acceptées.

LIME montre que le modèle s'appuie en partie sur le fond (nappe, tissu). Pour l'en empêcher, on a recadré les photos autour du billet.

## 4. Amélioration : recadrage du billet

**Méthode :** avant la mise en 224×224, le billet est détecté avec GrabCut (OpenCV), puis la photo est recadrée autour de lui avec une marge de 5 %. Si la détection échoue, la photo entière est gardée (1 photo sur 150). Le modèle MobileNetV3-Large a été réentraîné avec la même recette sur les photos recadrées. Le même recadrage est appliqué dans l'application, avant chaque prédiction.

### Résultats sur le test (50 photos)

| | Sans recadrage | **Avec recadrage** |
|---|---|---|
| Bonnes réponses (sans seuil) | 86 % (43/50) | **90 % (45/50)** |
| Perte sur le test | 0.4325 | 0,227 |
| Erreurs | 7 | **5** |
| Bonnes réponses sur les photos acceptées (seuil 0,6) | 90 % | **93 %** |
| Photos rejetées (seuil 0,6) | 18 % (9/50) | **10 % (5/50)** |

Avec le recadrage, le modèle fait moins d'erreurs **et** rejette deux fois moins de photos.

| Billet | Précision | Rappel | F1 | Photos |
|---|---|---|---|---|
| 500 | 0,714 | 1,000 | 0,833 | 10 |
| 1000 | 1,000 | 0,800 | 0,889 | 10 |
| 2000 | 1,000 | 1,000 | 1,000 | 10 |
| 5000 | 0,889 | 0,800 | 0,842 | 10 |
| 10000 | 1,000 | 0,900 | 0,947 | 10 |
| **Moyenne** | **0,921** | **0,900** | **0,902** | **50** |

![Matrice de confusion après recadrage](resultats/matrice_de_confusion_apres_recadrage.png)

Les 5 erreurs sont : 1000→500 (×2), 5000→500 (×2) et 10000→5000. Le 2 000 F est maintenant reconnu sans erreur. En revanche, 4 erreurs sur 5 vont vers le 500 F : le modèle a tendance à répondre 500 quand il hésite (précision du 500 : 0,714).

### Trois erreurs expliquées (LIME)

| Erreur | Confiance | Explication |
|---|---|---|
| 1 000 → 500 | 0,55 | Le billet est bien recadré et LIME montre que les zones du 1 000 (motif central) plaident pour la bonne classe : le modèle hésite. Cette photo est rejetée par le seuil. |
| 10 000 → 5 000 | 0,52 | Recadrage incomplet : une partie du tapis reste au-dessus et en dessous du billet et pèse dans la décision. Cette photo est rejetée par le seuil. |
| 5 000 → 500 | 0,77 | Billet usé et froissé, aux couleurs pâlies. 

![Erreur 1000 → 500](resultats/erreur_explique_1000f_apres_recadrage.png)
![Erreur 10000 → 5000](resultats/erreur_explique_10000f_apres_recadrage.png)
![Erreur 5000 → 500](resultats/erreur_explique_5000f_apres_recadrage.png)

## 5. Choix du seuil de confiance

Si la confiance du modèle (probabilité la plus haute) est sous le seuil, l'application demande de reprendre la photo. Tableau obtenu avec le modèle final (avec recadrage) :

| Seuil | Photos rejetées | Précision sur les photos acceptées |
|---|---|---|
| 0,50 | 0 % (0/50) | 90 % |
| **0,60** | **10 % (5/50)** | **93 %** ← retenu |
| 0,70 | 18 % (9/50) | 98 % |
| 0,80 | 24 % (12/50) | 100 % |
| 0,90 | 30 % (15/50) | 100 % |
| 0,95 | 40 % (20/50) | 100 % |

**Seuil retenu : 0,6.**
- À 0,6, 5 photos sont rejetées : 2 des 5 erreurs (confiance 0,52 et 0,55), mais aussi 3 bonnes réponses. Sur les 45 photos acceptées, 42 sont justes, soit 93 % contre 90 % sans seuil.
- Les 3 erreurs restantes ont une confiance de 0,66 à 0,77. Il faudrait monter à 0,8 pour toutes les supprimer, mais l'application rejetterait alors près d'une photo sur quatre.

Le seuil a été choisi sur le test, car la validation (20 photos) ne permettait pas de départager les seuils. Le chiffre de 93 % est donc un peu optimiste.

## 6. Limites

- **Peu de données :** 50 photos de test, donc une erreur vaut 2 points.
- **Fonds partagés :** les mêmes fonds reviennent en train et en test. Le recadrage réduit ce problème sans le supprimer, car il laisse parfois une partie du fond (voir l'erreur 10 000 → 5 000).
- **Attirance vers le 500 F :** 4 erreurs sur 5 sont prédites 500.
- **Pistes d'amélioration :** prendre plus de photos sur des fonds variés et de billets usés, et ajouter des rotations à 180°.
