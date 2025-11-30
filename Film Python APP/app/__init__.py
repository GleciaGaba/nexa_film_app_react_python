"""
Application Flask principale - Architecture MVP

Ce module initialise l'application Flask et configure les extensions.
"""

from flask import Flask
from flask_cors import CORS
from app.config import Config
from app.models.film_database import FilmDatabase


def create_app(config_class=Config):
    """
    Factory function pour creer l'application Flask.
    
    Args:
        config_class: Classe de configuration
        
    Returns:
        Instance de l'application Flask
    """
    app = Flask(__name__)
    app.config.from_object(config_class)
    
    # Configuration CORS
    CORS(app)
    
    # Initialiser la base de donnees
    db = FilmDatabase(config_class.DATASETS_PATH)
    
    # Enregistrer les blueprints (routes)
    from app.routes import movies, home, stats
    
    # Initialiser les services avec la base de donnees
    movies.init_service(db)
    stats.init_service(db)
    
    app.register_blueprint(home.bp)
    app.register_blueprint(movies.bp)
    app.register_blueprint(stats.bp)
    
    # Stocker la base de donnees dans l'app pour y acceder si necessaire
    app.db = db
    
    return app
