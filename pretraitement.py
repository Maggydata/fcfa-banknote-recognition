"""Prétraitement des photos de billets, identique à celui de l'entraînement."""
import numpy as np
from PIL import Image, ImageOps
from pillow_heif import register_heif_opener

register_heif_opener()          # pour ouvrir les .HEIC 

TAILLE = 224


def preparer(chemin):
    """Ouvre une photo et renvoie une image RGB 224x224, sans déformation."""
    img = Image.open(chemin)
    img = ImageOps.exif_transpose(img).convert("RGB")
    # Réduit l'image, puis complète avec des marges noires
    return ImageOps.pad(img, (TAILLE, TAILLE),
                        method=Image.Resampling.LANCZOS, color=(0, 0, 0))


def image_vers_batch(img):
    """Image PIL -> batch d'une image (1, 224, 224, 3) en float32, pixels 0–255."""
    return np.asarray(img, dtype="float32")[np.newaxis]
