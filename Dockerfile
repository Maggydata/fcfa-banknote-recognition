FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1
WORKDIR /app


COPY requirements-app.txt .
RUN pip install -r requirements-app.txt

COPY pretraitement.py predire.py api.py app.py demarrer.sh ./
COPY model/mobilenetv3large_v2.keras model/
COPY .streamlit/config.toml .streamlit/

EXPOSE 8501
CMD ["sh", "demarrer.sh"]
