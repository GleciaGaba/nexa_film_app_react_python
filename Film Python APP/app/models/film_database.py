"""
Modele pour la gestion des donnees de films en memoire.

Charge directement dataset_enrichi.csv au demarrage et fournit
une interface pour acceder aux donnees et gerer les films fictifs.
"""

import pandas as pd
import os
from typing import Optional, Dict, List
from datetime import datetime
from pathlib import Path


# Constantes
NOM_FICHIER_DATASET = "dataset_enrichi.csv"
PREFIXE_ID_FICTIF = "tt"
DEBUT_ID_FICTIF = 1000000
VALEURS_PAR_DEFAUT = {
    "titleType": "movie",
    "isAdult": 0,
    "runtimeMinutes": 90,
    "averageRating": 7.0,
    "numVotes": 100
}


class FilmDatabase:
    """
    Classe pour gerer les donnees de films en memoire.
    
    Charge directement dataset_enrichi.csv au demarrage et fournit
    des methodes pour acceder aux donnees et gerer les films fictifs.
    """
    
    def __init__(self, datasets_path: str = "imdb_datasets"):
        """
        Initialise la base de donnees de films.
        
        Args:
            datasets_path: Chemin vers le dossier contenant les datasets CSV
        """
        self.datasets_path = datasets_path
        self.df_films_enrichi: Optional[pd.DataFrame] = None
        self.films_fictifs: List[Dict] = []
        
        self._charger_donnees()
    
    def _charger_donnees(self) -> None:
        """
        Charge dataset_enrichi.csv directement.
        
        En cas d'erreur, cree un DataFrame vide pour eviter les crashes.
        """
        try:
            print("[INFO] Chargement des donnees de films...")
            
            chemin_fichier = self._obtenir_chemin_dataset_enrichi()
            self._verifier_fichier_existe(chemin_fichier)
            
            self.df_films_enrichi = self._charger_fichier_csv(chemin_fichier)
            
            self._afficher_statistiques_chargement()
                
        except FileNotFoundError as e:
            print(f"[ERREUR] {e}")
            self._initialiser_dataframe_vide()
        except Exception as e:
            print(f"[ERREUR] Erreur lors du chargement des donnees: {e}")
            self._initialiser_dataframe_vide()
    
    def _obtenir_chemin_dataset_enrichi(self) -> str:
        """
        Determine le chemin complet vers dataset_enrichi.csv.
        
        Returns:
            Chemin complet vers le fichier
        """
        # Si le chemin est absolu ou contient le nom du fichier
        if os.path.isabs(self.datasets_path) or self.datasets_path.endswith('.csv'):
            if os.path.isfile(self.datasets_path):
                return self.datasets_path
            return os.path.join(self.datasets_path, NOM_FICHIER_DATASET)
        
        # Sinon, chercher dans le dossier data/imdb_datasets
        fichier_actuel = Path(__file__).resolve()
        chemin_base = fichier_actuel.parent.parent / "data" / self.datasets_path
        
        return str(chemin_base / NOM_FICHIER_DATASET)
    
    @staticmethod
    def _verifier_fichier_existe(chemin_fichier: str) -> None:
        """
        Verifie que le fichier existe, sinon leve une exception.
        
        Args:
            chemin_fichier: Chemin vers le fichier a verifier
        
        Raises:
            FileNotFoundError: Si le fichier n'existe pas
        """
        if not os.path.exists(chemin_fichier):
            raise FileNotFoundError(
                f"Le fichier {NOM_FICHIER_DATASET} n'existe pas dans {os.path.dirname(chemin_fichier)}. "
                "Veuillez d'abord executer creer_nouvelles_colonnes.py pour creer le fichier."
            )
    
    @staticmethod
    def _charger_fichier_csv(chemin_fichier: str) -> pd.DataFrame:
        """
        Charge un fichier CSV en DataFrame.
        
        Args:
            chemin_fichier: Chemin vers le fichier CSV
        
        Returns:
            DataFrame charge
        """
        print(f"[INFO] Chargement de {NOM_FICHIER_DATASET} depuis {os.path.dirname(chemin_fichier)}")
        return pd.read_csv(chemin_fichier, low_memory=False)
    
    def _afficher_statistiques_chargement(self) -> None:
        """Affiche les statistiques apres le chargement."""
        if self.df_films_enrichi is not None:
            print(f"[OK] {len(self.df_films_enrichi):,} films charges avec succes")
            print(f"     Colonnes: {len(self.df_films_enrichi.columns)}")
    
    def _initialiser_dataframe_vide(self) -> None:
        """Initialise un DataFrame vide en cas d'erreur."""
        self.df_films_enrichi = pd.DataFrame()
    
    def ajouter_film_fictif(self, film_data: Dict) -> Dict:
        """
        Ajoute un film fictif a la liste en memoire.
        
        Args:
            film_data: Dictionnaire contenant les donnees du film
        
        Returns:
            Dictionnaire avec le film ajoute (incluant un ID unique)
        """
        film_id = self._generer_id_fictif()
        film = self._creer_film_fictif(film_data, film_id)
        
        self.films_fictifs.append(film)
        print(f"[OK] Film fictif ajoute: {film['primaryTitle']}")
        
        return film
    
    def _generer_id_fictif(self) -> str:
        """
        Genere un ID unique pour un film fictif.
        
        Returns:
            ID unique au format "ttXXXXXXXX"
        """
        numero = len(self.films_fictifs) + DEBUT_ID_FICTIF
        return f"{PREFIXE_ID_FICTIF}{numero:07d}"
    
    def _creer_film_fictif(self, film_data: Dict, film_id: str) -> Dict:
        """
        Cree un dictionnaire de film fictif avec toutes les donnees requises.
        
        Args:
            film_data: Donnees du film fournies
            film_id: ID unique genere
        
        Returns:
            Dictionnaire complet du film
        """
        annee_actuelle = datetime.now().year
        
        return {
            "tconst": film_id,
            "titleType": film_data.get("titleType", VALEURS_PAR_DEFAUT["titleType"]),
            "primaryTitle": film_data.get("primaryTitle", ""),
            "originalTitle": film_data.get(
                "originalTitle", 
                film_data.get("primaryTitle", "")
            ),
            "isAdult": film_data.get("isAdult", VALEURS_PAR_DEFAUT["isAdult"]),
            "startYear": film_data.get("startYear", annee_actuelle),
            "endYear": film_data.get("endYear", None),
            "runtimeMinutes": film_data.get("runtimeMinutes", VALEURS_PAR_DEFAUT["runtimeMinutes"]),
            "genres": film_data.get("genres", ""),
            "averageRating": film_data.get("averageRating", VALEURS_PAR_DEFAUT["averageRating"]),
            "numVotes": film_data.get("numVotes", VALEURS_PAR_DEFAUT["numVotes"]),
            "date_ajout": datetime.now().isoformat(),
            "fictif": True
        }
    
    def obtenir_tous_films(self, limit: Optional[int] = None) -> List[Dict]:
        """
        Retourne tous les films (reels + fictifs).
        
        Args:
            limit: Nombre maximum de films a retourner
        
        Returns:
            Liste de dictionnaires contenant les films
        """
        films = []
        
        # Ajouter les films reels
        films.extend(self._obtenir_films_reels(limit))
        
        # Ajouter les films fictifs
        films.extend(self.films_fictifs)
        
        # Appliquer la limite finale si necessaire
        return films[:limit] if limit else films
    
    def _obtenir_films_reels(self, limit: Optional[int] = None) -> List[Dict]:
        """
        Retourne les films reels depuis le DataFrame.
        
        Args:
            limit: Nombre maximum de films a retourner
        
        Returns:
            Liste de dictionnaires contenant les films reels
        """
        if self.df_films_enrichi is None or self.df_films_enrichi.empty:
            return []
        
        df_limite = (
            self.df_films_enrichi.head(limit) 
            if limit 
            else self.df_films_enrichi
        )
        
        films = df_limite.to_dict('records')
        
        # Marquer comme non fictifs
        for film in films:
            film['fictif'] = False
        
        return films
