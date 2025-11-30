"""
Script de test pour verifier le bon fonctionnement des services.
"""

import sys
from pathlib import Path

# Ajouter le repertoire racine du projet au PYTHONPATH
fichier_actuel = Path(__file__).resolve()
projet_root = fichier_actuel.parent.parent.parent
if str(projet_root) not in sys.path:
    sys.path.insert(0, str(projet_root))

from app.models.film_database import FilmDatabase
from app.services.movie_service import MovieService
from app.services.stats_service import StatsService


def test_film_database():
    """Test de FilmDatabase."""
    print("=" * 60)
    print("TEST 1: FilmDatabase")
    print("=" * 60)
    
    db = FilmDatabase()
    
    # Test 1.1: Chargement des donnees
    assert db.df_films_enrichi is not None, "Le DataFrame devrait etre charge"
    assert not db.df_films_enrichi.empty, "Le DataFrame ne devrait pas etre vide"
    print(f"✓ Donnees chargees: {len(db.df_films_enrichi):,} films")
    print(f"✓ Colonnes: {len(db.df_films_enrichi.columns)}")
    
    # Test 1.2: Colonnes attendues
    colonnes_attendues = ['tconst', 'primaryTitle', 'startYear', 'genres', 'averageRating']
    for col in colonnes_attendues:
        assert col in db.df_films_enrichi.columns, f"La colonne {col} devrait exister"
    print(f"✓ Colonnes essentielles presentes")
    
    # Test 1.3: Ajout d'un film fictif
    film_test = {
        "primaryTitle": "Test Movie",
        "startYear": 2024,
        "genres": "Action,Comedy",
        "averageRating": 8.5
    }
    film_ajoute = db.ajouter_film_fictif(film_test)
    assert film_ajoute['fictif'] is True, "Le film devrait etre marque comme fictif"
    assert len(db.films_fictifs) == 1, "Il devrait y avoir 1 film fictif"
    print(f"✓ Film fictif ajoute: {film_ajoute['primaryTitle']}")
    
    # Test 1.4: Obtenir tous les films
    tous_films = db.obtenir_tous_films(limit=5)
    assert len(tous_films) == 5, "Devrait retourner 5 films"
    print(f"✓ Obtenir tous les films: {len(tous_films)} films")
    
    print("✓ FilmDatabase: TOUS LES TESTS REUSSIS\n")


def test_movie_service():
    """Test de MovieService."""
    print("=" * 60)
    print("TEST 2: MovieService")
    print("=" * 60)
    
    db = FilmDatabase()
    service = MovieService(db)
    
    # Test 2.1: get_movies sans filtres
    result = service.get_movies({})
    assert 'films' in result, "Le resultat devrait contenir 'films'"
    assert 'nombre_films' in result, "Le resultat devrait contenir 'nombre_films'"
    assert result['nombre_films'] > 0, "Il devrait y avoir des films"
    print(f"✓ get_movies sans filtres: {result['nombre_films']} films")
    
    # Test 2.2: get_movies avec filtres
    filters = {
        'annee_min': 2000,
        'annee_max': 2010,
        'rating_min': 7.0,
        'limit': 10
    }
    result = service.get_movies(filters)
    assert result['nombre_films'] <= 10, "Devrait respecter la limite"
    print(f"✓ get_movies avec filtres: {result['nombre_films']} films")
    
    # Test 2.3: get_top_rating
    top_films = service.get_top_rating(n=5)
    assert len(top_films) == 5, "Devrait retourner 5 films"
    assert all('averageRating' in film for film in top_films), "Tous les films devraient avoir un rating"
    print(f"✓ get_top_rating: {len(top_films)} films")
    
    # Test 2.4: search_by_title
    resultats = service.search_by_title("action")
    assert isinstance(resultats, list), "Devrait retourner une liste"
    print(f"✓ search_by_title('action'): {len(resultats)} films trouves")
    
    # Test 2.5: get_by_genre
    films_genre = service.get_by_genre("Comedy", {'limit': 5})
    assert isinstance(films_genre, list), "Devrait retourner une liste"
    assert len(films_genre) <= 5, "Devrait respecter la limite"
    print(f"✓ get_by_genre('Comedy'): {len(films_genre)} films")
    
    # Test 2.6: add_fictional_movie
    film_data = {
        "primaryTitle": "Service Test Movie",
        "startYear": 2024,
        "genres": "Drama",
        "averageRating": 9.0
    }
    film_ajoute = service.add_fictional_movie(film_data)
    assert film_ajoute['fictif'] is True, "Le film devrait etre fictif"
    print(f"✓ add_fictional_movie: {film_ajoute['primaryTitle']}")
    
    print("✓ MovieService: TOUS LES TESTS REUSSIS\n")


def test_filtres_avances():
    """Test des filtres avances."""
    print("=" * 60)
    print("TEST 3: Filtres Avances")
    print("=" * 60)
    
    db = FilmDatabase()
    service = MovieService(db)
    
    # Test 3.1: Filtre par annee exacte
    result = service.get_movies({'annee': 2000, 'limit': 5})
    print(f"✓ Filtre annee 2000: {result['nombre_films']} films")
    
    # Test 3.2: Filtre par genre
    result = service.get_movies({'genre': 'Action', 'limit': 5})
    print(f"✓ Filtre genre Action: {result['nombre_films']} films")
    
    # Test 3.3: Filtre par rating
    result = service.get_movies({'rating_min': 8.0, 'rating_max': 9.0, 'limit': 5})
    print(f"✓ Filtre rating 8.0-9.0: {result['nombre_films']} films")
    
    # Test 3.4: Filtre par votes
    result = service.get_movies({'votes_min': 1000, 'limit': 5})
    print(f"✓ Filtre votes >= 1000: {result['nombre_films']} films")
    
    # Test 3.5: Filtre par duree
    result = service.get_movies({'duree_min': 90, 'duree_max': 120, 'limit': 5})
    print(f"✓ Filtre duree 90-120 min: {result['nombre_films']} films")
    
    # Test 3.6: Filtres combines
    filters = {
        'annee_min': 2000,
        'annee_max': 2010,
        'rating_min': 7.0,
        'votes_min': 100,
        'limit': 10
    }
    result = service.get_movies(filters)
    print(f"✓ Filtres combines: {result['nombre_films']} films")
    
    print("✓ Filtres Avances: TOUS LES TESTS REUSSIS\n")


def test_performances():
    """Test des performances."""
    print("=" * 60)
    print("TEST 4: Performances")
    print("=" * 60)
    
    import time
    
    db = FilmDatabase()
    service = MovieService(db)
    
    # Test 4.1: Temps de chargement
    start = time.time()
    db2 = FilmDatabase()
    load_time = time.time() - start
    print(f"✓ Temps de chargement: {load_time:.3f} secondes")
    
    # Test 4.2: Temps de recherche
    start = time.time()
    result = service.get_movies({'limit': 100})
    search_time = time.time() - start
    print(f"✓ Temps de recherche (100 films): {search_time:.3f} secondes")
    
    # Test 4.3: Temps de top rating
    start = time.time()
    top = service.get_top_rating(n=50)
    top_time = time.time() - start
    print(f"✓ Temps top rating (50 films): {top_time:.3f} secondes")
    
    print("✓ Performances: TESTS REUSSIS\n")


def test_stats_service():
    """Test de StatsService."""
    print("=" * 60)
    print("TEST 5: StatsService")
    print("=" * 60)
    
    db = FilmDatabase()
    service = StatsService(db)
    
    # Test 5.1: get_general_stats
    stats = service.get_general_stats()
    assert 'films_reels' in stats, "Devrait contenir 'films_reels'"
    assert 'films_fictifs' in stats, "Devrait contenir 'films_fictifs'"
    assert 'total_films' in stats, "Devrait contenir 'total_films'"
    assert stats['total_films'] == stats['films_reels'] + stats['films_fictifs']
    print(f"✓ get_general_stats: {stats['total_films']} films au total")
    
    # Test 5.2: Genres disponibles
    if 'genres_disponibles' in stats:
        assert isinstance(stats['genres_disponibles'], list)
        assert len(stats['genres_disponibles']) > 0
        print(f"✓ Genres disponibles: {len(stats['genres_disponibles'])} genres")
    
    # Test 5.3: get_column_stats pour une colonne numerique
    colonne_stats = service.get_column_stats('averageRating')
    assert 'moyenne' in colonne_stats, "Devrait contenir 'moyenne'"
    assert 'mediane' in colonne_stats, "Devrait contenir 'mediane'"
    assert 'minimum' in colonne_stats, "Devrait contenir 'minimum'"
    assert 'maximum' in colonne_stats, "Devrait contenir 'maximum'"
    print(f"✓ get_column_stats('averageRating'): moyenne = {colonne_stats['moyenne']:.2f}")
    
    # Test 5.4: get_column_stats avec filtres
    colonne_stats_filtre = service.get_column_stats('averageRating', {'rating_min': 7.0})
    assert 'moyenne' in colonne_stats_filtre or 'erreur' in colonne_stats_filtre
    print(f"✓ get_column_stats avec filtres: OK")
    
    # Test 5.5: get_column_stats pour colonne inexistante
    result = service.get_column_stats('colonne_inexistante')
    assert 'erreur' in result, "Devrait retourner une erreur"
    print(f"✓ Gestion erreur colonne inexistante: OK")
    
    # Test 5.6: get_column_stats pour colonne non numerique
    result = service.get_column_stats('primaryTitle')
    assert 'erreur' in result, "Devrait retourner une erreur"
    print(f"✓ Gestion erreur colonne non numerique: OK")
    
    print("✓ StatsService: TOUS LES TESTS REUSSIS\n")


def main():
    """Fonction principale de test."""
    print("\n" + "=" * 60)
    print("SUITE DE TESTS - Film Database & Movie Service")
    print("=" * 60 + "\n")
    
    try:
        test_film_database()
        test_movie_service()
        test_filtres_avances()
        test_performances()
        test_stats_service()
        
        print("=" * 60)
        print("✓ TOUS LES TESTS REUSSIS!")
        print("=" * 60)
        print("\nLe code fonctionne correctement! ✓\n")
        
    except AssertionError as e:
        print(f"\n✗ ERREUR DE TEST: {e}")
        return 1
    except Exception as e:
        print(f"\n✗ ERREUR INATTENDUE: {e}")
        import traceback
        traceback.print_exc()
        return 1
    
    return 0


if __name__ == "__main__":
    exit(main())

