"""
Service pour les calculs statistiques.

Contient la logique metier pour calculer et retourner
des statistiques sur les donnees de films.
"""

import pandas as pd
from typing import Optional, Dict, List
from app.models.film_database import FilmDatabase


class StatsService:
    """
    Service pour les calculs statistiques.
    
    Fournit des methodes pour calculer des statistiques
    sur les donnees de films (generales, par colonne, etc.).
    """
    
    def __init__(self, db: FilmDatabase):
        """
        Initialise le service.
        
        Args:
            db: Instance de FilmDatabase
        """
        self.db = db
    
    def get_general_stats(self) -> Dict:
        """
        Retourne les statistiques generales.
        
        Returns:
            Dictionnaire avec les statistiques generales
        """
        stats = {
            "films_reels": self._compter_films_reels(),
            "films_fictifs": len(self.db.films_fictifs),
            "total_films": 0
        }
        
        stats["total_films"] = stats["films_reels"] + stats["films_fictifs"]
        
        if self._donnees_disponibles():
            stats.update(self._calculer_stats_donnees())
        
        return stats
    
    def get_column_stats(self, colonne: str, filters: Optional[Dict] = None) -> Dict:
        """
        Calcule les statistiques d'une colonne numerique.
        
        Args:
            colonne: Nom de la colonne
            filters: Filtres optionnels (annee_min, annee_max, genre)
        
        Returns:
            Dictionnaire avec les statistiques de la colonne
        """
        if not self._donnees_disponibles():
            return {"erreur": "Les donnees ne sont pas disponibles"}
        
        # Verifier que la colonne existe
        erreur = self._verifier_colonne(colonne)
        if erreur:
            return erreur
        
        # Appliquer les filtres
        df_filtre = self._appliquer_filtres(filters or {})
        
        # Calculer les statistiques
        return self._calculer_stats_colonne(df_filtre, colonne, filters)
    
    # Methodes privees pour la gestion des donnees
    
    def _donnees_disponibles(self) -> bool:
        """
        Verifie si les donnees sont disponibles.
        
        Returns:
            True si les donnees sont disponibles, False sinon
        """
        df = self.db.df_films_enrichi
        return df is not None and not df.empty
    
    def _compter_films_reels(self) -> int:
        """
        Compte le nombre de films reels.
        
        Returns:
            Nombre de films reels
        """
        if self.db.df_films_enrichi is None:
            return 0
        return len(self.db.df_films_enrichi)
    
    # Methodes privees pour les statistiques generales
    
    def _calculer_stats_donnees(self) -> Dict:
        """
        Calcule les statistiques sur les donnees disponibles.
        
        Returns:
            Dictionnaire avec les statistiques
        """
        df = self.db.df_films_enrichi
        
        return {
            "genres_disponibles": self._extraire_genres_uniques(df),
            "annee_min": int(df['startYear'].min()),
            "annee_max": int(df['startYear'].max()),
            "rating_moyen": float(df['averageRating'].mean())
        }
    
    def _extraire_genres_uniques(self, df: pd.DataFrame) -> List[str]:
        """
        Extrait la liste des genres uniques.
        
        Args:
            df: DataFrame contenant les donnees
        
        Returns:
            Liste triee des genres uniques
        """
        genres_uniques = set()
        
        for genres_str in df['genres'].dropna():
            genres_list = str(genres_str).split(',')
            genres_uniques.update(genre.strip() for genre in genres_list)
        
        return sorted(genres_uniques)
    
    # Methodes privees pour les statistiques de colonnes
    
    def _verifier_colonne(self, colonne: str) -> Optional[Dict]:
        """
        Verifie que la colonne existe et est numerique.
        
        Args:
            colonne: Nom de la colonne a verifier
        
        Returns:
            Dictionnaire d'erreur si probleme, None sinon
        """
        if colonne not in self.db.df_films_enrichi.columns:
            colonnes_numeriques = self._obtenir_colonnes_numeriques()
            return {
                "erreur": f"La colonne '{colonne}' n'existe pas",
                "colonnes_numeriques_disponibles": colonnes_numeriques
            }
        
        if not pd.api.types.is_numeric_dtype(self.db.df_films_enrichi[colonne]):
            return {
                "erreur": f"La colonne '{colonne}' n'est pas numerique",
                "type": str(self.db.df_films_enrichi[colonne].dtype)
            }
        
        return None
    
    def _obtenir_colonnes_numeriques(self) -> List[str]:
        """
        Retourne la liste des colonnes numeriques disponibles.
        
        Returns:
            Liste des noms de colonnes numeriques
        """
        return [
            col for col in self.db.df_films_enrichi.columns
            if pd.api.types.is_numeric_dtype(self.db.df_films_enrichi[col])
        ]
    
    def _appliquer_filtres(self, filters: Dict) -> pd.DataFrame:
        """
        Applique les filtres sur le DataFrame.
        
        Args:
            filters: Dictionnaire contenant les filtres
        
        Returns:
            DataFrame filtre
        """
        df = self.db.df_films_enrichi.copy()
        
        if filters.get('annee_min'):
            df = df[df['startYear'] >= filters['annee_min']]
        
        if filters.get('annee_max'):
            df = df[df['startYear'] <= filters['annee_max']]
        
        if filters.get('genre'):
            genre = filters['genre']
            df = df[df['genres'].str.contains(genre, case=False, na=False)]
        
        return df
    
    def _calculer_stats_colonne(
        self, 
        df: pd.DataFrame, 
        colonne: str, 
        filters: Optional[Dict]
    ) -> Dict:
        """
        Calcule les statistiques d'une colonne numerique.
        
        Args:
            df: DataFrame filtre
            colonne: Nom de la colonne
            filters: Filtres appliques
        
        Returns:
            Dictionnaire avec les statistiques
        """
        serie = df[colonne].dropna()
        
        if len(serie) == 0:
            return {
                "erreur": f"Aucune donnee disponible pour la colonne '{colonne}' avec les filtres appliques"
            }
        
        return {
            "colonne": colonne,
            "nombre_valeurs": len(serie),
            "valeurs_manquantes": int(df[colonne].isna().sum()),
            "moyenne": float(serie.mean()),
            "mediane": float(serie.median()),
            "minimum": float(serie.min()),
            "maximum": float(serie.max()),
            "ecart_type": float(serie.std()),
            "quartile_25": float(serie.quantile(0.25)),
            "quartile_75": float(serie.quantile(0.75)),
            "variance": float(serie.var()),
            "filtres_appliques": filters or {}
        }
