"""
Routes pour les operations sur les films.

Gere toutes les routes API liees aux films :
- Liste des films avec filtres
- Top films par rating
- Recherche par titre
- Films par genre
- Ajout de films fictifs
"""

from flask import Blueprint, jsonify, request
from typing import Dict, Optional
from app.services.movie_service import MovieService
from app.models.film_database import FilmDatabase


bp = Blueprint('movies', __name__, url_prefix='/movies')

# Service sera initialise lors de la creation de l'app
movie_service: Optional[MovieService] = None


def init_service(db: FilmDatabase) -> None:
    """
    Initialise le service avec la base de donnees.
    
    Args:
        db: Instance de FilmDatabase
    """
    global movie_service
    movie_service = MovieService(db)


def _verifier_service() -> bool:
    """
    Verifie que le service est initialise.
    
    Returns:
        True si le service est initialise, False sinon
    """
    return movie_service is not None


def _extraire_filtres() -> Dict:
    """
    Extrait les filtres depuis les parametres de la requete.
    
    Returns:
        Dictionnaire avec les filtres (sans les valeurs None)
    """
    filters = {
        'limit': request.args.get('limit', type=int),
        'annee': request.args.get('annee', type=int),
        'annee_min': request.args.get('annee_min', type=int),
        'annee_max': request.args.get('annee_max', type=int),
        'genre': request.args.get('genre', type=str),
        'rating_min': request.args.get('rating_min', type=float),
        'rating_max': request.args.get('rating_max', type=float),
        'votes_min': request.args.get('votes_min', type=int),
        'duree_min': request.args.get('duree_min', type=int),
        'duree_max': request.args.get('duree_max', type=int),
    }
    
    # Retirer les valeurs None
    return {k: v for k, v in filters.items() if v is not None}


def _valider_limit(limit: Optional[int]) -> Optional[Dict]:
    """
    Valide le parametre limit.
    
    Args:
        limit: Valeur du parametre limit
    
    Returns:
        Dictionnaire d'erreur si invalide, None sinon
    """
    if limit is not None and limit <= 0:
        return {"erreur": "Le parametre 'limit' doit etre un entier positif"}
    return None


def _valider_n(n: int) -> Optional[Dict]:
    """
    Valide le parametre n.
    
    Args:
        n: Valeur du parametre n
    
    Returns:
        Dictionnaire d'erreur si invalide, None sinon
    """
    if n <= 0:
        return {"erreur": "Le parametre 'n' doit etre un entier positif"}
    return None


@bp.route('', methods=['GET'])
@bp.route('/', methods=['GET'])
def get_movies():
    """
    Retourne tous les films avec filtres optionnels.
    
    Parametres de requete:
        - limit: Nombre maximum de films
        - annee: Annee exacte
        - annee_min: Annee minimum
        - annee_max: Annee maximum
        - genre: Genre du film
        - rating_min: Rating minimum
        - rating_max: Rating maximum
        - votes_min: Nombre minimum de votes
        - duree_min: Duree minimum (minutes)
        - duree_max: Duree maximum (minutes)
    
    Returns:
        JSON avec la liste des films et les filtres appliques
    """
    try:
        if not _verifier_service():
            return jsonify({"erreur": "Service non initialise"}), 500
        
        filters = _extraire_filtres()
        
        # Valider le parametre limit
        erreur_limit = _valider_limit(filters.get('limit'))
        if erreur_limit:
            return jsonify(erreur_limit), 400
        
        result = movie_service.get_movies(filters)
        
        if 'erreur' in result:
            return jsonify(result), 500
        
        return jsonify(result), 200
        
    except Exception as e:
        return jsonify({"erreur": f"Erreur lors de la recuperation des films: {str(e)}"}), 500


@bp.route('/top_rating', methods=['GET'])
def get_top_rating():
    """
    Retourne le top N films par rating.
    
    Parametres de requete:
        - n: Nombre de films (defaut: 10)
        - votes_min: Nombre minimum de votes (optionnel)
    
    Returns:
        JSON avec la liste des top films
    """
    try:
        if not _verifier_service():
            return jsonify({"erreur": "Service non initialise"}), 500
        
        n = request.args.get('n', default=10, type=int)
        votes_min = request.args.get('votes_min', type=int)
        
        # Valider le parametre n
        erreur_n = _valider_n(n)
        if erreur_n:
            return jsonify(erreur_n), 400
        
        top_films = movie_service.get_top_rating(n=n, votes_min=votes_min)
        
        return jsonify({
            "nombre_films": len(top_films),
            "top_films": top_films
        }), 200
        
    except Exception as e:
        return jsonify({"erreur": f"Erreur lors de la recuperation du top rating: {str(e)}"}), 500


@bp.route('/<titre>', methods=['GET'])
def get_movie_by_title(titre: str):
    """
    Recherche un film par titre.
    
    Args:
        titre: Titre du film a rechercher
    
    Returns:
        JSON avec la liste des films trouves
    """
    try:
        if not _verifier_service():
            return jsonify({"erreur": "Service non initialise"}), 500
        
        films = movie_service.search_by_title(titre)
        
        if not films:
            return jsonify({
                "message": f"Aucun film trouve avec le titre '{titre}'",
                "films": []
            }), 404
        
        return jsonify({
            "nombre_films": len(films),
            "films": films
        }), 200
        
    except Exception as e:
        return jsonify({"erreur": f"Erreur lors de la recherche: {str(e)}"}), 500


@bp.route('/genre/<genre>', methods=['GET'])
def get_movies_by_genre(genre: str):
    """
    Retourne les films d'un genre specifique.
    
    Args:
        genre: Genre du film
    
    Parametres de requete:
        - limit: Nombre maximum de films
        - rating_min: Rating minimum
        - votes_min: Nombre minimum de votes
    
    Returns:
        JSON avec la liste des films du genre
    """
    try:
        if not _verifier_service():
            return jsonify({"erreur": "Service non initialise"}), 500
        
        filters = {
            'limit': request.args.get('limit', type=int),
            'rating_min': request.args.get('rating_min', type=float),
            'votes_min': request.args.get('votes_min', type=int),
        }
        filters = {k: v for k, v in filters.items() if v is not None}
        
        # Valider le parametre limit
        erreur_limit = _valider_limit(filters.get('limit'))
        if erreur_limit:
            return jsonify(erreur_limit), 400
        
        films = movie_service.get_by_genre(genre, filters)
        
        if not films:
            return jsonify({
                "message": f"Aucun film trouve pour le genre '{genre}'",
                "films": []
            }), 404
        
        return jsonify({
            "genre": genre,
            "nombre_films": len(films),
            "films": films
        }), 200
        
    except Exception as e:
        return jsonify({"erreur": f"Erreur lors de la recuperation des films par genre: {str(e)}"}), 500


@bp.route('', methods=['POST'])
@bp.route('/', methods=['POST'])
def add_movie():
    """
    Ajoute un film fictif.
    
    Body JSON requis avec au minimum:
        - primaryTitle: Titre du film (requis)
    
    Autres champs optionnels:
        - startYear, genres, averageRating, numVotes, etc.
    
    Returns:
        JSON avec le film ajoute
    """
    try:
        if not _verifier_service():
            return jsonify({"erreur": "Service non initialise"}), 500
        
        if not request.is_json:
            return jsonify({"erreur": "Le body doit etre au format JSON"}), 400
        
        data = request.get_json()
        
        if not data or 'primaryTitle' not in data or not data['primaryTitle']:
            return jsonify({"erreur": "Le champ 'primaryTitle' est requis"}), 400
        
        film_ajoute = movie_service.add_fictional_movie(data)
        
        return jsonify({
            "message": "Film ajoute avec succes",
            "film": film_ajoute
        }), 201
        
    except Exception as e:
        return jsonify({"erreur": f"Erreur lors de l'ajout du film: {str(e)}"}), 500
