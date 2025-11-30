"""
Classe pour explorer et charger les donnees IMDB depuis les fichiers CSV.

Cette classe permet de:
- Charger tous les fichiers CSV du dossier
- Afficher les dimensions (shape)
- Afficher les premieres lignes (head)
- Afficher les informations (info)
- Afficher les statistiques descriptives (describe)
- Analyser les valeurs manquantes

Exemple d'utilisation:
    explorateur = ExplorerLesDonnees("app/data/imdb_datasets")
    explorateur.charger_csv_en_dataframes()
    explorateur.afficher_shape("title.basics")
    explorateur.afficher_head("title.basics")
"""

import pandas as pd
import os
from typing import Optional, Dict, List


class ExplorerLesDonnees:
    """
    Classe pour charger et explorer les donnees IMDB.
    """
    
    def __init__(self, datasets_path: str = "imdb_datasets"):
        """
        Initialise l'explorateur.
        
        Args:
            datasets_path: Chemin vers le dossier contenant les fichiers CSV
        """
        self.datasets_path = datasets_path
        self.dataframes = {} 
    
    def charger_csv_en_dataframes(self):
        """
        Charge tous les fichiers CSV du dossier.
        
        Parcourt le dossier et charge tous les fichiers .csv automatiquement.
        """
        print("[INFO] Chargement des fichiers CSV...")
        print(f"Dossier: {self.datasets_path}\n")
        
        # Verifier que le dossier existe
        if not os.path.exists(self.datasets_path):
            print(f"[ERREUR] Le dossier '{self.datasets_path}' n'existe pas")
            return
        
        # Parcourir tous les fichiers du dossier
        fichiers_charges = 0
        for fichier in os.listdir(self.datasets_path):
            # Charger uniquement les fichiers CSV
            if fichier.endswith('.csv'):
                chemin_complet = os.path.join(self.datasets_path, fichier)
                
                try:
                    # Nom du DataFrame sans extension
                    nom_dataframe = fichier.replace(".csv", "")
                    
                    # Charger le CSV
                    print(f"  - Chargement de {fichier}...")
                    df = pd.read_csv(chemin_complet, low_memory=False)
                    
                    # Stocker dans le dictionnaire
                    self.dataframes[nom_dataframe] = df
                    fichiers_charges += 1
                    
                    print(f"    [OK] {len(df):,} lignes chargees")
                    
                    # Afficher shape, head, info et describe pour ce fichier
                    lignes, colonnes = df.shape
                    print(f"    Shape: {lignes:,} lignes x {colonnes} colonnes")
                    print(f"    Head (3 premieres lignes):")
                    print(df.head(3))
                    print(f"    Info (informations sur les colonnes):")
                    df.info()
                    print(f"    Describe (statistiques descriptives):")
                    print(df.describe())
                    print()
                    
                except Exception as e:
                    print(f"    [ERREUR] Impossible de charger {fichier}: {e}")
        
        if fichiers_charges > 0:
            print(f"\n[OK] {fichiers_charges} fichier(s) CSV charge(s)")
            print(f"DataFrames disponibles: {list(self.dataframes.keys())}")
        else:
            print("[ATTENTION] Aucun fichier CSV trouve")
    
    def get_dataframe(self, nom: str) -> Optional[pd.DataFrame]:
        """
        Recupere un DataFrame par son nom.
        
        Args:
            nom: Nom du DataFrame (ex: "title.basics")
        
        Returns:
            DataFrame ou None si non trouve
        """
        return self.dataframes.get(nom)
    
    def lister_dataframes_disponibles(self) -> List[str]:
        """Liste tous les DataFrames charges."""
        return list(self.dataframes.keys())
    
    def afficher_shape(self, nom: str) -> Optional[tuple]:
        """
        Affiche les dimensions du DataFrame (shape).
        
        Shape retourne (nombre_lignes, nombre_colonnes)
        Exemple: (1000000, 9) = 1 million de lignes, 9 colonnes
        
        Args:
            nom: Nom du DataFrame
        """
        df = self.get_dataframe(nom)
        if df is None:
            print(f"[ERREUR] DataFrame '{nom}' non trouve")
            return None
        
        lignes, colonnes = df.shape
        print(f"\n{'='*60}")
        print(f"SHAPE - Dimensions: {nom}")
        print(f"{'='*60}")
        print(f"Lignes: {lignes:,}")
        print(f"Colonnes: {colonnes}")
        print(f"Shape: {df.shape}")
        print(f"{'='*60}\n")
        
        return df.shape
    
    def afficher_head(self, nom: str, n: int = 5) -> Optional[pd.DataFrame]:
        """
        Affiche les N premieres lignes du DataFrame.
        
        Args:
            nom: Nom du DataFrame
            n: Nombre de lignes a afficher (defaut: 5)
        """
        df = self.get_dataframe(nom)
        if df is None:
            print(f"[ERREUR] DataFrame '{nom}' non trouve")
            return None
        
        print(f"\n{'='*60}")
        print(f"HEAD - Les {n} premieres lignes: {nom}")
        print(f"{'='*60}")
        print(df.head(n))
        print(f"{'='*60}\n")
        
        return df.head(n)
    
    def afficher_info(self, nom: str):
        """
        Affiche les informations sur les colonnes (types, valeurs non-nulles).
        
        Args:
            nom: Nom du DataFrame
        """
        df = self.get_dataframe(nom)
        if df is None:
            print(f"[ERREUR] DataFrame '{nom}' non trouve")
            return
        
        print(f"\n{'='*60}")
        print(f"INFO - Informations: {nom}")
        print(f"{'='*60}")
        df.info()
        print(f"{'='*60}\n")
    
    def afficher_describe(self, nom: str):
        """
        Affiche les statistiques descriptives du DataFrame (describe).
        
        Args:
            nom: Nom du DataFrame
        """
        df = self.get_dataframe(nom)
        if df is None:
            print(f"[ERREUR] DataFrame '{nom}' non trouve")
            return
        
        print(f"\n{'='*60}")
        print(f"DESCRIBE - Statistiques descriptives: {nom}")
        print(f"{'='*60}")
        print(df.describe())
        print(f"{'='*60}\n")
    
    def afficher_describe(self, nom: str):
        """
        Affiche les statistiques descriptives du DataFrame (describe).
        
        Describe donne les statistiques (moyenne, mediane, min, max, etc.)
        pour toutes les colonnes numeriques.
        
        Args:
            nom: Nom du DataFrame
        """
        df = self.get_dataframe(nom)
        if df is None:
            print(f"[ERREUR] DataFrame '{nom}' non trouve")
            return
        
        print(f"\n{'='*60}")
        print(f"DESCRIBE - Statistiques descriptives: {nom}")
        print(f"{'='*60}")
        print(df.describe())
        print(f"{'='*60}\n")
    
    def analyser_valeurs_manquantes(self) -> Dict:
        """
        Analyse les valeurs manquantes dans tous les DataFrames.
        
        Returns:
            Dictionnaire avec les resultats de l'analyse
        """
        resultats = {}
        
        print(f"\n{'='*60}")
        print("ANALYSE DES VALEURS MANQUANTES")
        print(f"{'='*60}\n")
        
        for nom, df in self.dataframes.items():
            valeurs_manquantes = df.isnull().sum()
            pourcentage = (valeurs_manquantes / len(df)) * 100
            
            resultats[nom] = {
                "total_lignes": len(df),
                "valeurs_manquantes": valeurs_manquantes.to_dict(),
                "pourcentage_manquantes": pourcentage.to_dict()
            }
            
            print(f"--- {nom} ---")
            print(f"Total lignes: {len(df):,}")
            print("Valeurs manquantes:")
            for col, nb in valeurs_manquantes.items():
                if nb > 0:
                    pct = pourcentage[col]
                    print(f"  - {col}: {nb:,} ({pct:.2f}%)")
            print()
        
        print(f"{'='*60}\n")
        return resultats
    
    def explorer_complet(self, nom: str, n_head: int = 5):
        """
        Exploration complete d'un DataFrame (shape + head + info).
        
        Args:
            nom: Nom du DataFrame
            n_head: Nombre de lignes pour head (defaut: 5)
        """
        print(f"\n{'#'*60}")
        print(f"# EXPLORATION: {nom}")
        print(f"{'#'*60}\n")
        
        self.afficher_shape(nom)
        self.afficher_head(nom, n=n_head)
        self.afficher_info(nom)
    
    def explorer_tous_les_fichiers(self, n_head: int = 5):
        """
        Explore tous les DataFrames charges.
        
        Args:
            n_head: Nombre de lignes pour head (defaut: 5)
        """
        if not self.dataframes:
            print("[ATTENTION] Aucun DataFrame charge")
            return
        
        print(f"\n{'#'*60}")
        print("# EXPLORATION DE TOUS LES FICHIERS")
        print(f"{'#'*60}\n")
        
        for nom in self.dataframes.keys():
            self.explorer_complet(nom, n_head=n_head)
            print("-"*60 + "\n")


# EXEMPLE D'UTILISATION

if __name__ == "__main__":
   
    import sys
    from pathlib import Path
    
    # Chemin vers le dossier imdb_datasets
    fichier_actuel = Path(__file__).resolve()
    datasets_path = str(fichier_actuel.parent / "imdb_datasets")
    
    print("="*60)
    print("EXEMPLE - EXPLORATION DES DONNEES IMDB")
    print("="*60)
    print(f"\nDossier: {datasets_path}\n")
    
    # Creer l'explorateur
    explorateur = ExplorerLesDonnees(datasets_path)
    
    # Charger tous les CSV
    explorateur.charger_csv_en_dataframes()
    
    # Afficher la liste
    dataframes = explorateur.lister_dataframes_disponibles()
    if dataframes:
        print(f"\nDataFrames disponibles: {dataframes}")
        
        # L'exploration (shape, head, info, describe) a deja ete faite lors du chargement
        print("\n[INFO] L'exploration (shape, head, info, describe) a ete faite pour chaque fichier lors du chargement.")
    else:
        print("\n[ERREUR] Aucun fichier CSV trouve")
        sys.exit(1)
