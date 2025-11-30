"""
Configuration de l'application Flask.
"""

import os
from pathlib import Path


class Config:
    """Configuration de base de l'application."""
    
    # Flask
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'
    DEBUG = os.environ.get('FLASK_DEBUG', 'True').lower() == 'true'
    
    # Chemins
    # Le dossier imdb_datasets est maintenant dans app/data/
    BASE_DIR = Path(__file__).parent  # app/
    DATASETS_DIR = BASE_DIR / "data" / "imdb_datasets"
    
    # Configuration des donnees
    DATASETS_PATH = str(DATASETS_DIR)


class DevelopmentConfig(Config):
    """Configuration pour le developpement."""
    DEBUG = True


class ProductionConfig(Config):
    """Configuration pour la production."""
    DEBUG = False


# Mapping des configurations
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}

