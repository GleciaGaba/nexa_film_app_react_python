"""
Script de test global pour toutes les routes.

Execute tous les tests des routes (home, movies, stats) en une seule fois.
"""

import sys
from pathlib import Path

# Ajouter le repertoire racine du projet au PYTHONPATH
fichier_actuel = Path(__file__).resolve()
projet_root = fichier_actuel.parent.parent.parent
if str(projet_root) not in sys.path:
    sys.path.insert(0, str(projet_root))

from app import create_app
from app.config import DevelopmentConfig


# ============================================================================
# TESTS DES ROUTES HOME
# ============================================================================

def test_home_route():
    """Test de la route home."""
    print("=" * 60)
    print("TEST: Route Home")
    print("=" * 60)
    
    app = create_app(DevelopmentConfig)
    client = app.test_client()
    
    # Test 1: Route GET /
    print("\n1. Test GET /")
    response = client.get('/')
    
    assert response.status_code == 200, f"Status code devrait etre 200, obtenu {response.status_code}"
    print(f"✓ Status code: {response.status_code}")
    
    data = response.get_json()
    assert data is not None, "La reponse devrait etre du JSON"
    assert 'message' in data, "La reponse devrait contenir 'message'"
    assert 'version' in data, "La reponse devrait contenir 'version'"
    assert 'routes' in data, "La reponse devrait contenir 'routes'"
    print(f"✓ Message: {data['message']}")
    print(f"✓ Version: {data['version']}")
    print(f"✓ Nombre de routes documentees: {len(data['routes'])}")
    
    # Test 2: Verification des routes documentees
    print("\n2. Verification des routes documentees")
    routes = data['routes']
    assert isinstance(routes, dict), "Les routes devraient etre un dictionnaire"
    assert len(routes) > 0, "Il devrait y avoir au moins une route documentee"
    
    routes_attendues = [
        "GET /",
        "GET /movies",
        "GET /movies/top_rating",
        "GET /movies/stats"
    ]
    
    for route in routes_attendues:
        assert route in routes, f"La route {route} devrait etre documentee"
        print(f"✓ Route documentee: {route}")
    
    print("\n" + "=" * 60)
    print("✓ Tous les tests de la route home sont passes!")
    print("=" * 60)


# ============================================================================
# TESTS DES ROUTES MOVIES
# ============================================================================

def test_get_movies():
    """Test de la route GET /movies."""
    print("=" * 60)
    print("TEST: Route GET /movies")
    print("=" * 60)
    
    app = create_app(DevelopmentConfig)
    client = app.test_client()
    
    # Test 1: GET /movies sans parametres
    print("\n1. Test GET /movies (sans parametres)")
    response = client.get('/movies')
    
    assert response.status_code == 200, f"Status code devrait etre 200, obtenu {response.status_code}"
    print(f"✓ Status code: {response.status_code}")
    
    data = response.get_json()
    assert data is not None, "La reponse devrait etre du JSON"
    assert 'films' in data, "La reponse devrait contenir 'films'"
    assert 'nombre_films' in data, "La reponse devrait contenir 'nombre_films'"
    assert isinstance(data['films'], list), "Les films devraient etre une liste"
    print(f"✓ Nombre de films retournes: {data['nombre_films']}")
    
    # Test 2: GET /movies avec limit
    print("\n2. Test GET /movies?limit=5")
    response = client.get('/movies?limit=5')
    
    assert response.status_code == 200
    data = response.get_json()
    assert data['nombre_films'] <= 5, "Le nombre de films devrait etre <= 5"
    print(f"✓ Nombre de films avec limit=5: {data['nombre_films']}")
    
    # Test 3: GET /movies avec filtres
    print("\n3. Test GET /movies avec filtres")
    response = client.get('/movies?annee_min=2000&annee_max=2010&limit=10')
    
    assert response.status_code == 200
    data = response.get_json()
    print(f"✓ Films filtres par annee: {data['nombre_films']} films")
    
    # Test 4: GET /movies avec limit invalide
    print("\n4. Test GET /movies?limit=-1 (invalide)")
    response = client.get('/movies?limit=-1')
    
    assert response.status_code == 400, "Status code devrait etre 400 pour limit invalide"
    data = response.get_json()
    assert 'erreur' in data, "La reponse devrait contenir une erreur"
    print(f"✓ Erreur correctement retournee: {data['erreur']}")
    
    print("\n" + "=" * 60)
    print("✓ Tous les tests de GET /movies sont passes!")
    print("=" * 60)


def test_get_top_rating():
    """Test de la route GET /movies/top_rating."""
    print("\n" + "=" * 60)
    print("TEST: Route GET /movies/top_rating")
    print("=" * 60)
    
    app = create_app(DevelopmentConfig)
    client = app.test_client()
    
    # Test 1: GET /movies/top_rating sans parametres (defaut n=10)
    print("\n1. Test GET /movies/top_rating (defaut)")
    response = client.get('/movies/top_rating')
    
    assert response.status_code == 200
    data = response.get_json()
    assert 'top_films' in data, "La reponse devrait contenir 'top_films'"
    assert 'nombre_films' in data, "La reponse devrait contenir 'nombre_films'"
    assert len(data['top_films']) <= 10, "Le nombre de films devrait etre <= 10"
    print(f"✓ Nombre de top films: {data['nombre_films']}")
    
    # Test 2: GET /movies/top_rating avec n=5
    print("\n2. Test GET /movies/top_rating?n=5")
    response = client.get('/movies/top_rating?n=5')
    
    assert response.status_code == 200
    data = response.get_json()
    assert len(data['top_films']) <= 5, "Le nombre de films devrait etre <= 5"
    print(f"✓ Nombre de top films avec n=5: {data['nombre_films']}")
    
    # Test 3: GET /movies/top_rating avec votes_min
    print("\n3. Test GET /movies/top_rating?n=3&votes_min=1000")
    response = client.get('/movies/top_rating?n=3&votes_min=1000')
    
    assert response.status_code == 200
    data = response.get_json()
    print(f"✓ Top films avec votes_min: {data['nombre_films']} films")
    
    # Test 4: GET /movies/top_rating avec n invalide
    print("\n4. Test GET /movies/top_rating?n=-1 (invalide)")
    response = client.get('/movies/top_rating?n=-1')
    
    assert response.status_code == 400, "Status code devrait etre 400 pour n invalide"
    data = response.get_json()
    assert 'erreur' in data, "La reponse devrait contenir une erreur"
    print(f"✓ Erreur correctement retournee: {data['erreur']}")
    
    print("\n" + "=" * 60)
    print("✓ Tous les tests de GET /movies/top_rating sont passes!")
    print("=" * 60)


def test_search_by_title():
    """Test de la route GET /movies/<titre>."""
    print("\n" + "=" * 60)
    print("TEST: Route GET /movies/<titre>")
    print("=" * 60)
    
    app = create_app(DevelopmentConfig)
    client = app.test_client()
    
    # Test 1: Recherche d'un film existant
    print("\n1. Test GET /movies/The Matrix")
    response = client.get('/movies/The Matrix')
    
    # La recherche peut retourner 200 avec des resultats ou 404 si aucun resultat
    data = response.get_json()
    assert 'films' in data or 'message' in data, "La reponse devrait contenir 'films' ou 'message'"
    
    if response.status_code == 200:
        assert 'nombre_films' in data, "La reponse devrait contenir 'nombre_films'"
        print(f"✓ Films trouves: {data['nombre_films']}")
        if data['nombre_films'] > 0:
            film = data['films'][0]
            assert 'primaryTitle' in film, "Le film devrait avoir un titre"
            print(f"✓ Premier film trouve: {film['primaryTitle']}")
    else:
        assert response.status_code == 404, "Status code devrait etre 404 si aucun film trouve"
        print(f"✓ Aucun film trouve (comportement attendu)")
    
    # Test 2: Recherche d'un film inexistant
    print("\n2. Test GET /movies/FilmInexistantXYZ123")
    response = client.get('/movies/FilmInexistantXYZ123')
    
    assert response.status_code == 404, "Status code devrait etre 404 pour film inexistant"
    data = response.get_json()
    assert 'message' in data, "La reponse devrait contenir un message"
    print(f"✓ Message d'erreur: {data['message']}")
    
    print("\n" + "=" * 60)
    print("✓ Tous les tests de GET /movies/<titre> sont passes!")
    print("=" * 60)


def test_get_by_genre():
    """Test de la route GET /movies/genre/<genre>."""
    print("\n" + "=" * 60)
    print("TEST: Route GET /movies/genre/<genre>")
    print("=" * 60)
    
    app = create_app(DevelopmentConfig)
    client = app.test_client()
    
    # Test 1: Films par genre Action
    print("\n1. Test GET /movies/genre/Action")
    response = client.get('/movies/genre/Action')
    
    assert response.status_code == 200
    data = response.get_json()
    assert 'films' in data, "La reponse devrait contenir 'films'"
    assert 'genre' in data, "La reponse devrait contenir 'genre'"
    assert data['genre'] == 'Action', "Le genre devrait etre Action"
    print(f"✓ Films du genre {data['genre']}: {data['nombre_films']} films")
    
    # Test 2: Films par genre avec filtres
    print("\n2. Test GET /movies/genre/Drama?limit=5&rating_min=8.0")
    response = client.get('/movies/genre/Drama?limit=5&rating_min=8.0')
    
    assert response.status_code == 200
    data = response.get_json()
    assert data['nombre_films'] <= 5, "Le nombre de films devrait etre <= 5"
    print(f"✓ Films filtres: {data['nombre_films']} films")
    
    # Test 3: Genre inexistant
    print("\n3. Test GET /movies/genre/GenreInexistantXYZ")
    response = client.get('/movies/genre/GenreInexistantXYZ')
    
    assert response.status_code == 404, "Status code devrait etre 404 pour genre inexistant"
    data = response.get_json()
    assert 'message' in data, "La reponse devrait contenir un message"
    print(f"✓ Message d'erreur: {data['message']}")
    
    print("\n" + "=" * 60)
    print("✓ Tous les tests de GET /movies/genre/<genre> sont passes!")
    print("=" * 60)


def test_add_movie():
    """Test de la route POST /movies."""
    print("\n" + "=" * 60)
    print("TEST: Route POST /movies")
    print("=" * 60)
    
    app = create_app(DevelopmentConfig)
    client = app.test_client()
    
    # Test 1: Ajout d'un film valide
    print("\n1. Test POST /movies (film valide)")
    film_data = {
        "primaryTitle": "Test Movie 2024",
        "startYear": 2024,
        "genres": "Action,Comedy",
        "averageRating": 8.5,
        "numVotes": 1000
    }
    
    response = client.post('/movies', json=film_data)
    
    assert response.status_code == 201, f"Status code devrait etre 201, obtenu {response.status_code}"
    data = response.get_json()
    assert 'message' in data, "La reponse devrait contenir un message"
    assert 'film' in data, "La reponse devrait contenir le film ajoute"
    assert data['film']['primaryTitle'] == film_data['primaryTitle']
    print(f"✓ Film ajoute: {data['film']['primaryTitle']}")
    
    # Test 2: Ajout sans primaryTitle (invalide)
    print("\n2. Test POST /movies (sans primaryTitle)")
    response = client.post('/movies', json={"startYear": 2024})
    
    assert response.status_code == 400, "Status code devrait etre 400"
    data = response.get_json()
    assert 'erreur' in data, "La reponse devrait contenir une erreur"
    print(f"✓ Erreur correctement retournee: {data['erreur']}")
    
    # Test 3: Ajout avec body non-JSON
    print("\n3. Test POST /movies (body non-JSON)")
    response = client.post('/movies', data="not json")
    
    assert response.status_code == 400, "Status code devrait etre 400"
    data = response.get_json()
    assert 'erreur' in data, "La reponse devrait contenir une erreur"
    print(f"✓ Erreur correctement retournee: {data['erreur']}")
    
    print("\n" + "=" * 60)
    print("✓ Tous les tests de POST /movies sont passes!")
    print("=" * 60)


# ============================================================================
# TESTS DES ROUTES STATS
# ============================================================================

def test_get_general_stats():
    """Test de la route GET /movies/stats."""
    print("=" * 60)
    print("TEST: Route GET /movies/stats")
    print("=" * 60)
    
    app = create_app(DevelopmentConfig)
    client = app.test_client()
    
    # Test 1: GET /movies/stats
    print("\n1. Test GET /movies/stats")
    response = client.get('/movies/stats')
    
    assert response.status_code == 200, f"Status code devrait etre 200, obtenu {response.status_code}"
    print(f"✓ Status code: {response.status_code}")
    
    data = response.get_json()
    assert data is not None, "La reponse devrait etre du JSON"
    
    # Verification des champs attendus
    champs_attendus = ['films_reels', 'films_fictifs', 'total_films']
    for champ in champs_attendus:
        assert champ in data, f"La reponse devrait contenir '{champ}'"
        print(f"✓ {champ}: {data[champ]}")
    
    # Verification des types
    assert isinstance(data['films_reels'], int), "films_reels devrait etre un entier"
    assert isinstance(data['films_fictifs'], int), "films_fictifs devrait etre un entier"
    assert isinstance(data['total_films'], int), "total_films devrait etre un entier"
    
    # Verification de la coherence
    assert data['total_films'] == data['films_reels'] + data['films_fictifs'], \
        "total_films devrait etre la somme de films_reels et films_fictifs"
    
    # Verification des statistiques supplementaires (si presentes)
    if 'annees' in data:
        print(f"✓ Plage d'annees: {data['annees']}")
    
    if 'genres' in data:
        assert isinstance(data['genres'], list), "genres devrait etre une liste"
        print(f"✓ Nombre de genres uniques: {len(data['genres'])}")
    
    if 'statistiques' in data:
        print(f"✓ Statistiques supplementaires disponibles")
    
    print("\n" + "=" * 60)
    print("✓ Tous les tests de GET /movies/stats sont passes!")
    print("=" * 60)


def test_get_column_stats():
    """Test de la route GET /movies/stats/<colonne>."""
    print("\n" + "=" * 60)
    print("TEST: Route GET /movies/stats/<colonne>")
    print("=" * 60)
    
    app = create_app(DevelopmentConfig)
    client = app.test_client()
    
    # Test 1: Statistiques d'une colonne numerique valide
    print("\n1. Test GET /movies/stats/averageRating")
    response = client.get('/movies/stats/averageRating')
    
    assert response.status_code == 200, f"Status code devrait etre 200, obtenu {response.status_code}"
    print(f"✓ Status code: {response.status_code}")
    
    data = response.get_json()
    assert data is not None, "La reponse devrait etre du JSON"
    
    # Verification des champs attendus
    champs_attendus = ['colonne', 'moyenne', 'mediane', 'ecart_type', 'minimum', 'maximum', 'nombre_valeurs']
    for champ in champs_attendus:
        assert champ in data, f"La reponse devrait contenir '{champ}'"
    
    assert data['colonne'] == 'averageRating', "La colonne devrait etre 'averageRating'"
    assert isinstance(data['moyenne'], (int, float)), "moyenne devrait etre numerique"
    assert isinstance(data['mediane'], (int, float)), "mediane devrait etre numerique"
    assert isinstance(data['minimum'], (int, float)), "minimum devrait etre numerique"
    assert isinstance(data['maximum'], (int, float)), "maximum devrait etre numerique"
    assert isinstance(data['nombre_valeurs'], int), "nombre_valeurs devrait etre un entier"
    
    print(f"✓ Colonne: {data['colonne']}")
    print(f"✓ Moyenne: {data['moyenne']:.2f}")
    print(f"✓ Mediane: {data['mediane']:.2f}")
    print(f"✓ Minimum: {data['minimum']}")
    print(f"✓ Maximum: {data['maximum']}")
    print(f"✓ Nombre de valeurs: {data['nombre_valeurs']}")
    
    # Test 2: Statistiques avec filtres
    print("\n2. Test GET /movies/stats/averageRating?annee_min=2000&annee_max=2010")
    response = client.get('/movies/stats/averageRating?annee_min=2000&annee_max=2010')
    
    assert response.status_code == 200
    data = response.get_json()
    assert 'filtres_appliques' in data, "La reponse devrait contenir 'filtres_appliques'"
    print(f"✓ Filtres appliques: {data['filtres_appliques']}")
    
    # Test 3: Statistiques avec filtre genre
    print("\n3. Test GET /movies/stats/numVotes?genre=Action")
    response = client.get('/movies/stats/numVotes?genre=Action')
    
    assert response.status_code == 200
    data = response.get_json()
    assert data['colonne'] == 'numVotes', "La colonne devrait etre 'numVotes'"
    print(f"✓ Statistiques pour numVotes avec genre Action")
    print(f"  Moyenne: {data['moyenne']:.2f}")
    
    # Test 4: Colonne inexistante
    print("\n4. Test GET /movies/stats/ColonneInexistante")
    response = client.get('/movies/stats/ColonneInexistante')
    
    assert response.status_code == 404, "Status code devrait etre 404 pour colonne inexistante"
    data = response.get_json()
    assert 'erreur' in data, "La reponse devrait contenir une erreur"
    print(f"✓ Erreur correctement retournee: {data['erreur']}")
    
    # Test 5: Colonne non numerique
    print("\n5. Test GET /movies/stats/primaryTitle (non numerique)")
    response = client.get('/movies/stats/primaryTitle')
    
    assert response.status_code == 400, "Status code devrait etre 400 pour colonne non numerique"
    data = response.get_json()
    assert 'erreur' in data, "La reponse devrait contenir une erreur"
    print(f"✓ Erreur correctement retournee: {data['erreur']}")
    
    # Test 6: Autres colonnes numeriques
    print("\n6. Test GET /movies/stats/runtimeMinutes")
    response = client.get('/movies/stats/runtimeMinutes')
    
    assert response.status_code == 200
    data = response.get_json()
    assert data['colonne'] == 'runtimeMinutes'
    print(f"✓ Statistiques pour runtimeMinutes")
    print(f"  Moyenne: {data['moyenne']:.2f} minutes")
    
    print("\n" + "=" * 60)
    print("✓ Tous les tests de GET /movies/stats/<colonne> sont passes!")
    print("=" * 60)


# ============================================================================
# FONCTION PRINCIPALE
# ============================================================================

def run_all_tests():
    """Execute tous les tests des routes."""
    print("\n" + "=" * 70)
    print(" " * 20 + "TESTS COMPLETS DE TOUTES LES ROUTES")
    print("=" * 70)
    
    try:
        # Test des routes home
        print("\n" + "=" * 70)
        print("PARTIE 1: TESTS DES ROUTES HOME")
        print("=" * 70)
        test_home_route()
        
        # Test des routes movies
        print("\n" + "=" * 70)
        print("PARTIE 2: TESTS DES ROUTES MOVIES")
        print("=" * 70)
        print("\n" + "=" * 60)
        print("TESTS COMPLETS DES ROUTES MOVIES")
        print("=" * 60)
        test_get_movies()
        test_get_top_rating()
        test_search_by_title()
        test_get_by_genre()
        test_add_movie()
        print("\n" + "=" * 60)
        print("✓ TOUS LES TESTS DES ROUTES MOVIES SONT PASSES!")
        print("=" * 60)
        
        # Test des routes stats
        print("\n" + "=" * 70)
        print("PARTIE 3: TESTS DES ROUTES STATS")
        print("=" * 70)
        print("\n" + "=" * 60)
        print("TESTS COMPLETS DES ROUTES STATS")
        print("=" * 60)
        test_get_general_stats()
        test_get_column_stats()
        print("\n" + "=" * 60)
        print("✓ TOUS LES TESTS DES ROUTES STATS SONT PASSES!")
        print("=" * 60)
        
        print("\n" + "=" * 70)
        print(" " * 15 + "✓ TOUS LES TESTS SONT PASSES AVEC SUCCES!")
        print("=" * 70)
        print("\nResume:")
        print("  ✓ Routes home: OK")
        print("  ✓ Routes movies: OK")
        print("  ✓ Routes stats: OK")
        print("\n")
        
    except AssertionError as e:
        print("\n" + "=" * 70)
        print(" " * 20 + "ERREUR DANS LES TESTS")
        print("=" * 70)
        print(f"Erreur: {str(e)}")
        sys.exit(1)
    except Exception as e:
        print("\n" + "=" * 70)
        print(" " * 20 + "ERREUR INATTENDUE")
        print("=" * 70)
        print(f"Erreur: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    run_all_tests()
