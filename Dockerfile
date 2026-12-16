# Image de base légère avec Python
FROM python:3.12-slim

# Dossier de travail dans le conteneur
WORKDIR /app

# Installer d'abord les dépendances (étape mise en cache par Docker)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copier le code de l'application
COPY app/ ./app/

# Sécurité : ne pas exécuter l'application en tant que root
RUN useradd --create-home appuser
USER appuser

# Port de l'API
EXPOSE 8000

# Commande lancée au démarrage du conteneur
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
