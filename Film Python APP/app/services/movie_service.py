"""
Service pour la gestion des films.

Contient la logique metier pour les operations sur les films :
- Filtrage et recherche
- Recuperation des top films
- Gestion des films fictifs
"""

import pandas as pd
from typing import Optional, List, Dict
from app.models.film_database import FilmDatabase
from app.utils.helpers import convertir_film_en_dict


# Constantes pour les valeurs par defaut
VALEUR_MAX_ANNEE = 9999
VALEUR_MIN_DEFAUT = 0
VALEUR_MAX_RATING = 10


class MovieService:
    """
    Service pour les operations sur les films.
    
    Fournit des methodes pour filtrer, rechercher et recuperer
    les films depuis la base de donnees.
    """
    
    def __init__(self, db: FilmDatabase):
        """
        Initialise le service.
        
        Args:
            db: Instance de FilmDatabase
        """
        self.db = db
    
    def get_movies(self, filters: Dict) -> Dict:
        """
        Recupere les films avec filtres.
        
        Args:
            filters: Dictionnaire contenant les filtres
        
        Returns:
            Dictionnaire avec les films et les filtres appliques
        """
        if not self._donnees_disponibles():
            return {"erreur": "Les donnees ne sont pas disponibles"}
        
        # Filtrer les films reels
        df_filtre = self._appliquer_filtres_dataframe(filters)
        films_list = self._dataframe_vers_liste(df_filtre)
        
        # Ajouter les films fictifs qui correspondent
        films_list.extend(self._filtrer_films_fictifs(filters))
        
        # Appliquer la limite finale
        limit = filters.get('limit')
        if limit:
            films_list = films_list[:limit]
        
        return {
            "nombre_films": len(films_list),
            "filtres_appliques": filters,
            "films": films_list
        }
    
    def get_top_rating(self, n: int = 10, votes_min: Optional[int] = None) -> List[Dict]:
        """
        Recupere le top N films par rating.
        
        Args:
            n: Nombre de films
            votes_min: Votes minimum
        
        Returns:
            Liste des top films
        """
        if not self._donnees_disponibles():
            return []
        
        df_filtre = self.db.df_films_enrichi.copy()
        
        if votes_min is not None:
            df_filtre = df_filtre[df_filtre['numVotes'] >= votes_min]
        
        top_films = df_filtre.nlargest(n, 'averageRating')
        return self._dataframe_vers_liste(top_films)
    
    def search_by_title(self, titre: str) -> List[Dict]:
        """
        Recherche des films par titre.
        
        Args:
            titre: Titre a rechercher
        
        Returns:
            Liste des films trouves
        """
        if not self._donnees_disponibles():
            return []
        
        titre_lower = titre.lower()
        
        # Rechercher dans les films reels
        condition = (
            self.db.df_films_enrichi['primaryTitle'].str.contains(titre_lower, case=False, na=False) |
            self.db.df_films_enrichi['originalTitle'].str.contains(titre_lower, case=False, na=False)
        )
        df_filtre = self.db.df_films_enrichi[condition]
        films = self._dataframe_vers_liste(df_filtre)
        
        # Rechercher dans les films fictifs
        films.extend(self._rechercher_films_fictifs_par_titre(titre_lower))
        
        return films
    
    def get_by_genre(self, genre: str, filters: Dict) -> List[Dict]:
        """
        Recupere les films d'un genre.
        
        Args:
            genre: Genre a filtrer
            filters: Autres filtres (limit, rating_min, votes_min)
        
        Returns:
            Liste des films
        """
        if not self._donnees_disponibles():
            return []
        
        # Filtrer par genre
        df_genre = self._filtrer_par_genre_dataframe(genre)
        df_genre = self._appliquer_filtres_supplementaires(df_genre, filters)
        
        films_list = self._dataframe_vers_liste(df_genre)
        films_list.extend(self._rechercher_films_fictifs_par_genre(genre))
        
        return films_list
    
    def add_fictional_movie(self, film_data: Dict) -> Dict:
        """
        Ajoute un film fictif.
        
        Args:
            film_data: Donnees du film
        
        Returns:
            Film ajoute
        """
        return self.db.ajouter_film_fictif(film_data)
    
    # Methodes privees pour la gestion des donnees
    
    def _donnees_disponibles(self) -> bool:
        """
        Verifie si les donnees sont disponibles.
        
        Returns:
            True si les donnees sont disponibles, False sinon
        """
        df = self.db.df_films_enrichi
        return df is not None and not df.empty
    
    def _dataframe_vers_liste(self, df: pd.DataFrame) -> List[Dict]:
        """
        Convertit un DataFrame en liste de dictionnaires.
        
        Args:
            df: DataFrame a convertir
        
        Returns:
            Liste de dictionnaires
        """
        return [
            convertir_film_en_dict(row)
            for _, row in df.iterrows()
        ]
    
    # Methodes privees pour le filtrage
    
    def _appliquer_filtres_dataframe(self, filters: Dict) -> pd.DataFrame:
        """
        Applique tous les filtres sur le DataFrame.
        
        Args:
            filters: Dictionnaire contenant les filtres
        
        Returns:
            DataFrame filtre
        """
        df = self.db.df_films_enrichi.copy()
        
        df = self._appliquer_filtres_temporels(df, filters)
        df = self._appliquer_filtre_genre(df, filters)
        df = self._appliquer_filtres_notation(df, filters)
        df = self._appliquer_filtres_votes(df, filters)
        df = self._appliquer_filtres_duree(df, filters)
        
        # Limiter les resultats
        limit = filters.get('limit')
        if limit:
            df = df.head(limit)
        
        return df
    
    def _appliquer_filtres_temporels(self, df: pd.DataFrame, filters: Dict) -> pd.DataFrame:
        """Applique les filtres temporels (annee)."""
        if filters.get('annee'):
            df = df[df['startYear'] == filters['annee']]
        
        if filters.get('annee_min'):
            df = df[df['startYear'] >= filters['annee_min']]
        
        if filters.get('annee_max'):
            df = df[df['startYear'] <= filters['annee_max']]
        
        return df
    
    def _appliquer_filtre_genre(self, df: pd.DataFrame, filters: Dict) -> pd.DataFrame:
        """Applique le filtre par genre."""
        genre = filters.get('genre')
        if genre:
            df = df[df['genres'].str.contains(genre, case=False, na=False)]
        return df
    
    def _appliquer_filtres_notation(self, df: pd.DataFrame, filters: Dict) -> pd.DataFrame:
        """Applique les filtres de notation."""
        if filters.get('rating_min'):
            df = df[df['averageRating'] >= filters['rating_min']]
        
        if filters.get('rating_max'):
            df = df[df['averageRating'] <= filters['rating_max']]
        
        return df
    
    def _appliquer_filtres_votes(self, df: pd.DataFrame, filters: Dict) -> pd.DataFrame:
        """Applique les filtres de votes."""
        votes_min = filters.get('votes_min')
        if votes_min:
            df = df[df['numVotes'] >= votes_min]
        return df
    
    def _appliquer_filtres_duree(self, df: pd.DataFrame, filters: Dict) -> pd.DataFrame:
        """Applique les filtres de duree."""
        if filters.get('duree_min'):
            df = df[df['runtimeMinutes'] >= filters['duree_min']]
        
        if filters.get('duree_max'):
            df = df[df['runtimeMinutes'] <= filters['duree_max']]
        
        return df
    
    def _filtrer_par_genre_dataframe(self, genre: str) -> pd.DataFrame:
        """Filtre le DataFrame par genre."""
        return self.db.df_films_enrichi[
            self.db.df_films_enrichi['genres'].str.contains(genre, case=False, na=False)
        ].copy()
    
    def _appliquer_filtres_supplementaires(self, df: pd.DataFrame, filters: Dict) -> pd.DataFrame:
        """Applique les filtres supplementaires (rating, votes, limit)."""
        if filters.get('rating_min'):
            df = df[df['averageRating'] >= filters['rating_min']]
        
        if filters.get('votes_min'):
            df = df[df['numVotes'] >= filters['votes_min']]
        
        limit = filters.get('limit')
        if limit:
            df = df.head(limit)
        
        return df
    
    # Methodes privees pour les films fictifs
    
    def _filtrer_films_fictifs(self, filters: Dict) -> List[Dict]:
        """
        Filtre les films fictifs selon les criteres.
        
        Args:
            filters: Dictionnaire contenant les filtres
        
        Returns:
            Liste des films fictifs filtres
        """
        return [
            film
            for film in self.db.films_fictifs
            if self._film_fictif_correspond_filtres(film, filters)
        ]
    
    def _film_fictif_correspond_filtres(self, film: Dict, filters: Dict) -> bool:
        """
        Verifie si un film fictif correspond aux filtres.
        
        Args:
            film: Dictionnaire du film
            filters: Dictionnaire des filtres
        
        Returns:
            True si le film correspond, False sinon
        """
        # Filtre par annee exacte
        if filters.get('annee') and film.get('startYear') != filters['annee']:
            return False
        
        # Filtre par annee minimum
        annee_min = filters.get('annee_min')
        if annee_min and film.get('startYear', VALEUR_MIN_DEFAUT) < annee_min:
            return False
        
        # Filtre par annee maximum
        annee_max = filters.get('annee_max')
        if annee_max and film.get('startYear', VALEUR_MAX_ANNEE) > annee_max:
            return False
        
        # Filtre par genre
        genre = filters.get('genre')
        if genre and genre.lower() not in film.get('genres', '').lower():
            return False
        
        # Filtre par rating minimum
        rating_min = filters.get('rating_min')
        if rating_min and film.get('averageRating', VALEUR_MIN_DEFAUT) < rating_min:
            return False
        
        # Filtre par rating maximum
        rating_max = filters.get('rating_max')
        if rating_max and film.get('averageRating', VALEUR_MAX_RATING) > rating_max:
            return False
        
        # Filtre par votes minimum
        votes_min = filters.get('votes_min')
        if votes_min and film.get('numVotes', VALEUR_MIN_DEFAUT) < votes_min:
            return False
        
        # Filtre par duree minimum
        duree_min = filters.get('duree_min')
        if duree_min and film.get('runtimeMinutes', VALEUR_MIN_DEFAUT) < duree_min:
            return False
        
        # Filtre par duree maximum
        duree_max = filters.get('duree_max')
        if duree_max and film.get('runtimeMinutes', VALEUR_MAX_ANNEE) > duree_max:
            return False
        
        return True
    
    def _rechercher_films_fictifs_par_titre(self, titre_lower: str) -> List[Dict]:
        """
        Recherche des films fictifs par titre.
        
        Args:
            titre_lower: Titre en minuscules
        
        Returns:
            Liste des films fictifs trouves
        """
        return [
            film
            for film in self.db.films_fictifs
            if (
                titre_lower in film.get('primaryTitle', '').lower() or
                titre_lower in film.get('originalTitle', '').lower()
            )
        ]
    
    def _rechercher_films_fictifs_par_genre(self, genre: str) -> List[Dict]:
        """
        Recherche des films fictifs par genre.
        
        Args:
            genre: Genre a rechercher
        
        Returns:
            Liste des films fictifs trouves
        """
        genre_lower = genre.lower()
        return [
            film
            for film in self.db.films_fictifs
            if genre_lower in film.get('genres', '').lower()
        ]
