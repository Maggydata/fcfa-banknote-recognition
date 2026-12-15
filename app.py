"""Interface Streamlit : envoie la photo à l'API et affiche la prédiction.

Lancement (l'API doit tourner) : streamlit run app.py
"""
import os

import requests
import streamlit as st
from PIL import Image, ImageOps
from pillow_heif import register_heif_opener

register_heif_opener()

URL_API = os.environ.get("URL_API", "http://127.0.0.1:8000") + "/predire"

st.set_page_config(page_title="Billets FCFA", page_icon="💵", layout="centered")

# Barre latérale : informations sur le modèle
with st.sidebar:
    st.header("À propos")
    st.write("Modèle : **MobileNetV3-Large**, entraîné sur des photos de billets FCFA.")
    st.write("Billets reconnus : 500, 1000, 2000, 5000, 10 000.")

st.title("💵 Reconnaissance de billets FCFA")
st.caption("Importez la photo d'un billet : le modèle indique sa valeur.")

photo = st.file_uploader("Choisir une photo de billet",
                         type=["jpg", "jpeg", "png", "heic"])

if photo is not None:
    col_photo, col_resultat = st.columns(2, gap="large")

    with col_photo:
        # Affichage dans le bon sens (orientation EXIF)
        st.image(ImageOps.exif_transpose(Image.open(photo)), width="stretch")

    with col_resultat:
        with st.spinner("Prédiction en cours…"):
            try:
                reponse = requests.post(
                    URL_API,
                    files={"photo": (photo.name, photo.getvalue(), photo.type)},
                    timeout=60,
                )
            except requests.ConnectionError:
                st.error("API injoignable : lancer d'abord `uvicorn api:app`.")
                st.stop()

        if reponse.status_code != 200:
            st.error(reponse.json().get("detail", "Erreur de l'API."))
        else:
            resultat = reponse.json()
            confiance = resultat["confiance"]
            with st.container(border=True):
                if resultat["classe"] is None:
                    st.subheader("Billet non reconnu")
                    st.warning("Reprendre la photo : billet bien à plat, entier et éclairé.")
                else:
                    montant = f"{int(resultat['classe']):,}".replace(",", " ")
                    st.metric("Valeur du billet", f"{montant} FCFA")
                st.write(f"Confiance : **{confiance:.0%}**")
                st.progress(confiance)
