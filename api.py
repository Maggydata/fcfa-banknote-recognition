"""API de reconnaissance de billets FCFA.

Lancement : uvicorn api:app --reload
Puis ouvrir http://127.0.0.1:8000
"""
import tensorflow as tf
from fastapi import FastAPI, File, UploadFile
from fastapi.responses import HTMLResponse
from PIL import UnidentifiedImageError

from predire import CHEMIN_MODELE, SEUIL, predire

app = FastAPI(title="Reconnaissance de billets FCFA")
modele = tf.keras.models.load_model(CHEMIN_MODELE)   

FORMULAIRE = """
<form action="/predire" method="post" enctype="multipart/form-data">
  <input type="file" name="photo" accept="image/*,.heic" required>
  <button type="submit">Envoyer</button>
</form>
"""


def page(message=""):
    """Page HTML : message éventuel + formulaire d'envoi."""
    return HTMLResponse(f"""<!DOCTYPE html>
<html lang="fr">
<head><meta charset="utf-8"><title>Billets FCFA</title></head>
<body>
  <h1>Reconnaissance de billets FCFA</h1>
  {message}
  {FORMULAIRE}
</body>
</html>""")


@app.get("/", response_class=HTMLResponse)
def accueil():
    return page()


@app.post("/predire", response_class=HTMLResponse)
def predire_photo(photo: UploadFile = File(...)):
    try:
        classe, confiance = predire(photo.file, modele)
    except UnidentifiedImageError:
        return page("<p>Fichier illisible : envoyer une autre photo.</p>")

    if classe is None:
        return page(f"<p>Billet non reconnu (confiance {confiance:.2f} &lt; {SEUIL}) : "
                    "reprendre la photo</p>")
    return page(f"<p><strong>Billet de {classe} FCFA</strong> (confiance {confiance:.2f})</p>")
