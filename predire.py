"""Reconnaît un billet FCFA sur une photo.

Utilisation : python predire.py photo.jpg
"""
import sys
from pathlib import Path

import tensorflow as tf

from pretraitement import preparer, image_vers_batch

CLASSES = ["500", "1000", "2000", "5000", "10000"]   
SEUIL = 0.6                                         
CHEMIN_MODELE = Path(__file__).parent / "model" / "mobilenetv3large_v2.keras"


def predire(chemin_photo, modele):
    """Renvoie (classe, confiance) ; classe vaut None si la confiance est sous le seuil."""
    batch = image_vers_batch(preparer(chemin_photo))
    probas = modele.predict(batch, verbose=0)[0]       # 5 probabilités
    confiance = float(probas.max())
    classe = CLASSES[probas.argmax()] if confiance >= SEUIL else None
    return classe, confiance


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Utilisation : python predire.py photo.jpg")

    modele = tf.keras.models.load_model(CHEMIN_MODELE)
    classe, confiance = predire(sys.argv[1], modele)

    if classe is None:
        print(f"Billet non reconnu (confiance {confiance:.2f} < {SEUIL}) : reprendre la photo")
    else:
        print(f"Billet de {classe} FCFA (confiance {confiance:.2f})")
