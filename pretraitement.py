"""Prétraitement des photos de billets, identique à celui de l'entraînement."""
import cv2
import numpy as np
from PIL import Image, ImageOps
from pillow_heif import register_heif_opener

register_heif_opener()          # pour ouvrir les .HEIC

TAILLE = 224


def boite_billet(rgb, marge=0.05):
    """Renvoie (x0, y0, x1, y1) autour du billet, ou None si la détection échoue."""
    h, w = rgb.shape[:2]
    s = 600 / max(h, w)                                   # on travaille en petit, c'est plus rapide
    petit = cv2.resize(rgb, (int(w * s), int(h * s)))
    ph, pw = petit.shape[:2]

    m = int(0.05 * min(ph, pw))
    rect = (m, m, pw - 2 * m, ph - 2 * m)                 # on suppose le billet à l'intérieur de ce cadre
    masque = np.zeros((ph, pw), np.uint8)
    cv2.grabCut(cv2.cvtColor(petit, cv2.COLOR_RGB2BGR), masque, rect,
                np.zeros((1, 65)), np.zeros((1, 65)), 5, cv2.GC_INIT_WITH_RECT)

    avant_plan = np.where((masque == 1) | (masque == 3), 255, 0).astype(np.uint8)
    avant_plan = cv2.morphologyEx(avant_plan, cv2.MORPH_OPEN, np.ones((7, 7), np.uint8))
    contours, _ = cv2.findContours(avant_plan, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not contours:
        return None
    c = max(contours, key=cv2.contourArea)
    if cv2.contourArea(c) < 0.10 * ph * pw:               # trop petit → détection douteuse
        return None

    x, y, bw, bh = cv2.boundingRect(c)
    mx, my = int(marge * bw), int(marge * bh)
    x0, y0 = max(0, x - mx), max(0, y - my)
    x1, y1 = min(pw, x + bw + mx), min(ph, y + bh + my)
    return tuple(int(v / s) for v in (x0, y0, x1, y1))    # retour à la taille d'origine


def preparer(chemin):
    """Ouvre une photo, recadre le billet et renvoie une image RGB 224x224, sans déformation."""
    img = ImageOps.exif_transpose(Image.open(chemin)).convert("RGB")
    boite = boite_billet(np.array(img))
    if boite:                       # si la détection échoue, on garde la photo entière
        img = img.crop(boite)
    # Réduit l'image, puis complète avec des marges noires
    return ImageOps.pad(img, (TAILLE, TAILLE), color=(0, 0, 0))


def image_vers_batch(img):
    """Image PIL -> batch d'une image (1, 224, 224, 3) en float32, pixels 0–255."""
    return np.asarray(img, dtype="float32")[np.newaxis]
