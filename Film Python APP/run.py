"""
Point d'entree de l'application Flask avec architecture MVP.
"""

from app import create_app
from app.config import DevelopmentConfig

app = create_app(DevelopmentConfig)

if __name__ == '__main__':
   
    print("\nDEMARRAGE DE L'API FLASK POUR LES FILMS IMDB - ARCHITECTURE MVP")
    print("\nRoutes disponibles:")
    print("  GET  /movies                    - Liste tous les films")
    print("  GET  /movies/top_rating         - Top 10 films par rating")
    print("  GET  /movies/<titre>            - Film par titre")
    print("  GET  /movies/genre/<genre>      - Films par genre")
    print("  GET  /movies/stats              - Statistiques generales")
    print("  GET  /movies/stats/<colonne>    - Statistiques d'une colonne")
    print("  POST /movies                    - Ajouter un film fictif")
    
    
    app.run(debug=True, port=5000, host='0.0.0.0')

