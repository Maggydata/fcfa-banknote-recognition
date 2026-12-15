"""API de reconnaissance de billets FCFA.

Lancement : uvicorn api:app --reload
Test sans Streamlit : http://127.0.0.1:8000/docs
"""
import tensorflow as tf
from fastapi import FastAPI, File, HTTPException, UploadFile
from PIL import UnidentifiedImageError

from predire import CHEMIN_MODELE, SEUIL, predire

app = FastAPI(title="Reconnaissance de billets FCFA")
modele = tf.keras.models.load_model(CHEMIN_MODELE)


@app.post("/predire")
def predire_photo(photo: UploadFile = File(...)):
    """Renvoie {"classe", "confiance", "seuil"} ; classe vaut null si la photo est rejetée."""
    try:
        classe, confiance = predire(photo.file, modele)
    except UnidentifiedImageError:
        raise HTTPException(status_code=400, detail="Fichier illisible : envoyer une autre photo.")
    return {"classe": classe, "confiance": confiance, "seuil": SEUIL}
