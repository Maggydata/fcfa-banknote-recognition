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

**Prétraitement :** orientation EXIF corrigée, image mise en 224×224 sans déformation (marges noires).
**Augmentation (train seulement) :** rotations, zoom, luminosité, contraste, saturation et flou léger. Pas de miroir ni de changement de teinte.

## 2. Modèles comparés

| Modèle | Validation (précision) | Perte de validation |
|---|---|---|
| CNN maison (4 blocs, entraîné de zéro) | 0,85 | ~0,45 |
| EfficientNetB0 (pré-entraîné) | 0,75 | 0,76 |
| **MobileNetV3-Large (étape 2)** | **0,90–0,95** | **~0,2** |

MobileNetV3-Large a été entraîné en deux étapes : d'abord la nouvelle tête seule, puis un fine-tuning des 30 dernières couches avec un taux d'apprentissage très faible.

**Modèle retenu : MobileNetV3-Large**, parce que :
- il a la meilleure précision et la perte la plus basse en validation ;
- il est pré-entraîné sur ImageNet : avec seulement 80 photos d'entraînement, il a moins à apprendre que le CNN maison ;
- il est léger (3 millions de paramètres) et rapide, donc adapté à une application.

Avec 20 photos de validation, une photo vaut 5 points : l'écart entre les modèles reste indicatif.

## 3. Évaluation sur le test (50 photos)

**Taux de bonnes réponses : 86 % (43/50)**, sans seuil de confiance.

| Billet | Précision | Rappel | F1 | Photos |
|---|---|---|---|---|
| 500 | 0,909 | 1,000 | 0,952 | 10 |
| 1000 | 1,000 | 0,700 | 0,824 | 10 |
| 2000 | 0,818 | 0,900 | 0,857 | 10 |
| 5000 | 0,818 | 0,900 | 0,857 | 10 |
| 10000 | 0,800 | 0,800 | 0,800 | 10 |
| **Moyenne** | **0,869** | **0,860** | **0,858** | **50** |

![Matrice de confusion](resultats/matrice_de_confusion.png)

Le 1 000 F est le billet le moins bien reconnu (3 erreurs sur 10). Les 7 erreurs sont : 1000→2000 (×2), 1000→10000, 2000→500, 5000→10000 et 10000→5000 (×2).

### Trois erreurs expliquées (LIME)

LIME montre les zones de la photo qui ont pesé dans la décision (vert : pour la classe, rouge : contre).

| Erreur | Confiance | Explication |
|---|---|---|
| 1 000 → 10 000 | 0,43 | Billet à l'envers : le modèle hésite. Cette photo est rejetée par le seuil. |
| 2 000 → 500 | 0,92 | Le modèle s'appuie sur la nappe rayée, un fond présent dans les photos de 500 F. |
| 10 000 → 5 000 | 0,93 | Une partie de la décision vient du tissu autour du billet, pas seulement du billet. |

![Erreur 1000](resultats/erreur_explique_1000f.png)
![Erreur 2000](resultats/erreur_explique_2000f.png)
![Erreur 10000](resultats/erreur_explique_10000f.png)

## 4. Choix du seuil de confiance

Si la confiance du modèle (probabilité la plus haute) est sous le seuil, l'application demande de reprendre la photo.

| Seuil | Photos rejetées | Précision sur les photos acceptées |
|---|---|---|
| 0,50 | 8 % (4/50) | 89 % |
| **0,60** | **18 % (9/50)** | **90 %** ← retenu |
| 0,70 | 28 % (14/50) | 89 % |
| 0,80 | 36 % (18/50) | 91 % |
| 0,90 | 48 % (24/50) | 92 % |
| 0,95 | 68 % (34/50) | 100 % |

**Seuil retenu : 0,6.**
- À 0,6, 9 photos sont rejetées : 3 des 7 erreurs, mais aussi 6 bonnes réponses. Sur les 41 photos acceptées, 37 sont justes, soit 90 % contre 86 % sans seuil.
- Au-delà, on rejette beaucoup plus de photos pour presque aucun gain. Il faut monter à 0,95 pour supprimer toutes les erreurs, mais l'application rejetterait alors 2 photos sur 3.
- Les 4 erreurs restantes ont une confiance élevée (0,71 à 0,93) : le seuil ne peut pas les éliminer.

Le seuil a été choisi sur le test, car la validation (20 photos, une seule erreur) ne permettait pas de départager les seuils. Le chiffre de 90 % est donc un peu optimiste.

## 5. Limites

- **Peu de données :** 50 photos de test, donc une erreur vaut 2 points.
- **Fonds partagés :** les mêmes fonds reviennent en train et en test, et le modèle s'en sert parfois (voir LIME).
- **Pistes d'amélioration :** recadrer la photo autour du billet, prendre plus de photos sur des fonds variés et ajouter des rotations à 180°.
