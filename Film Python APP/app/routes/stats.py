"""
Routes pour les statistiques.

Gere toutes les routes API liees aux statistiques :
- Statistiques generales sur la base de donnees
- Statistiques descriptives d'une colonne numerique
"""

from flask import Blueprint, jsonify, request
from typing import Dict, Optional, Tuple
from app.services.stats_service import StatsService
from app.models.film_database import FilmDatabase


bp = Blueprint('stats', __name__, url_prefix='/movies')

# Service sera initialise lors de la creation de l'app
stats_service: Optional[StatsService] = None


def init_service(db: FilmDatabase) -> None:
    """
    Initialise le service avec la base de donnees.
    
    Args:
        db: Instance de FilmDatabase
    """
    global stats_service
    stats_service = StatsService(db)


def _verifier_service() -> bool:
    """
    Verifie que le service est initialise.
    
    Returns:
        True si le service est initialise, False sinon
    """
    return stats_service is not None


def _extraire_filtres_stats() -> Dict:
    """
    Extrait les filtres depuis les parametres de la requete.
    
    Returns:
        Dictionnaire avec les filtres (sans les valeurs None)
    """
    filters = {
        'annee_min': request.args.get('annee_min', type=int),
        'annee_max': request.args.get('annee_max', type=int),
        'genre': request.args.get('genre', type=str),
    }
    
    # Retirer les valeurs None
    return {k: v for k, v in filters.items() if v is not None}


def _determiner_code_statut_erreur(erreur: str) -> int:
    """
    Determine le code de statut HTTP approprie selon le type d'erreur.
    
    Args:
        erreur: Message d'erreur
    
    Returns:
        Code de statut HTTP (404, 400, ou 500)
    """
    if "n'existe pas" in erreur:
        return 404
    elif "n'est pas numerique" in erreur:
        return 400
    else:
        return 500


@bp.route('/stats', methods=['GET'])
def get_stats():
    """
    Retourne les statistiques generales sur la base de donnees.
    
    Returns:
        JSON avec les statistiques generales :
        - films_reels: Nombre de films reels
        - films_fictifs: Nombre de films fictifs
        - total_films: Total des films
        - annees: Plage d'annees (min, max)
        - genres: Liste des genres uniques
        - statistiques: Stats sur rating, votes, duree, etc.
    """
    try:
        if not _verifier_service():
            return jsonify({"erreur": "Service non initialise"}), 500
        
        stats = stats_service.get_general_stats()
        return jsonify(stats), 200
        
    except Exception as e:
        return jsonify({"erreur": f"Erreur lors de la recuperation des statistiques: {str(e)}"}), 500


@bp.route('/stats/<colonne>', methods=['GET'])
def get_stats_colonne(colonne: str):
    """
    Retourne les statistiques descriptives d'une colonne numerique.
    
    Args:
        colonne: Nom de la colonne numerique
    
    Parametres de requete:
        - annee_min: Annee minimum (filtre optionnel)
        - annee_max: Annee maximum (filtre optionnel)
        - genre: Genre du film (filtre optionnel)
    
    Returns:
        JSON avec les statistiques de la colonne :
        - colonne: Nom de la colonne
        - moyenne: Valeur moyenne
        - mediane: Valeur mediane
        - ecart_type: Ecart-type
        - min: Valeur minimum
        - max: Valeur maximum
        - nombre_valeurs: Nombre de valeurs non nulles
        - filtres_appliques: Filtres utilises (si presents)
    
    Codes de statut:
        - 200: Succes
        - 400: Colonne non numerique
        - 404: Colonne inexistante
        - 500: Erreur serveur
    """
    try:
        if not _verifier_service():
            return jsonify({"erreur": "Service non initialise"}), 500
        
        filters = _extraire_filtres_stats()
        
        result = stats_service.get_column_stats(
            colonne, 
            filters if filters else None
        )
        
        if 'erreur' in result:
            status_code = _determiner_code_statut_erreur(result['erreur'])
            return jsonify(result), status_code
        
        return jsonify(result), 200
        
    except Exception as e:
        return jsonify({"erreur": f"Erreur lors du calcul des statistiques: {str(e)}"}), 500
