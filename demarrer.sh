#!/bin/sh
set -e

# API en arrière-plan, accessible seulement à l'intérieur du conteneur
uvicorn api:app --host 127.0.0.1 --port 8000 &

# Interface Streamlit, accessible depuis l'extérieur
exec streamlit run app.py --server.address 0.0.0.0 --server.port 8501 --server.headless true
