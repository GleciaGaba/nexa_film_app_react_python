"""
Routes pour la page d'accueil de l'API.

Fournit une route d'accueil qui documente toutes les routes disponibles.
"""

from flask import Blueprint, jsonify


# Constantes
API_VERSION = "1.0"
API_ARCHITECTURE = "MVP"
API_MESSAGE = "API des donnees de films IMDB"

# Documentation des routes disponibles
ROUTES_DOCUMENTATION = {
    "GET /": "Page d'accueil",
    "GET /movies": "Liste tous les films (parametres optionnels: ?limit=N, ?annee=Y, ?genre=X, etc.)",
    "GET /movies/top_rating": "Top 10 films par rating (parametre optionnel: ?n=N)",
    "GET /movies/<titre>": "Informations detaillees d'un film par titre",
    "GET /movies/genre/<genre>": "Films d'un genre specifique",
    "GET /movies/stats": "Statistiques generales sur la base de donnees",
    "GET /movies/stats/<colonne>": "Statistiques descriptives d'une colonne numerique",
    "POST /movies": "Ajouter un film fictif (body JSON requis)"
}


bp = Blueprint('home', __name__)


@bp.route('/', methods=['GET'])
def home():
    """
    Route d'accueil de l'API.
    
    Retourne des informations sur l'API et la liste de toutes les routes disponibles.
    
    Returns:
        JSON avec les informations de l'API et la documentation des routes
    """
    return jsonify({
        "message": API_MESSAGE,
        "version": API_VERSION,
        "architecture": API_ARCHITECTURE,
        "routes": ROUTES_DOCUMENTATION
    }), 200
