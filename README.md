# fcfa-banknote-recognition
Classification des billets FCFA à partir d'une photo.

Le modèle (MobileNetV3-Large) reconnaît les billets de 500, 1000, 2000, 5000 et 10000 FCFA.
Une photo dont la confiance est inférieure au seuil est rejetée.

## Lancer l'application

### Avec Docker (recommandé)

L'image est publiée sur GitHub Container Registry (amd64 et arm64, donc aussi les Mac Apple Silicon).

```bash
docker run --rm --pull always -p 8501:8501 ghcr.io/maggydata/fcfa-banknote-recognition:latest
```

Puis ouvrir http://localhost:8501 et envoyer une photo de billet (jpg, jpeg, png ou heic).

Le conteneur démarre l'API (FastAPI) en interne et l'interface Streamlit sur le port 8501.
Le premier lancement peut prendre quelques secondes, le temps de charger le modèle.

### Sans Docker (en local)

Avec Python 3.11 :

```bash
git clone https://github.com/Maggydata/fcfa-banknote-recognition.git
cd fcfa-banknote-recognition
python -m venv .venv
source .venv/bin/activate          # Windows : .venv\Scripts\activate
pip install -r requirements-app.txt
```

Lancer l'API dans un premier terminal :

```bash
uvicorn api:app
```

Puis l'interface dans un second terminal :

```bash
streamlit run app.py
```

L'interface est sur http://localhost:8501.
L'API peut aussi être testée seule sur http://127.0.0.1:8000/docs.
