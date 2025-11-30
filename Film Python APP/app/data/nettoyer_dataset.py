"""
Classe pour nettoyer et fusionner les donnees de films IMDB.

Cette classe permet de:
- Fusionner les datasets
- Analyser les valeurs manquantes
- Nettoyer les valeurs manquantes
- Creer un fichier propre
"""

import pandas as pd
import os
from typing import Dict, Optional, List
from pathlib import Path


# Constantes
ANNEE_MIN = 1890
ANNEE_MAX = 2025
COLONNES_A_EXCLURE_PAR_DEFAUT = ["endYear"]
COLONNES_NUMERIQUES = ["startYear", "runtimeMinutes", "averageRating", "numVotes"]
SEPARATEUR = "=" * 60


class NettoyerDataset:
    """
    Classe pour nettoyer et fusionner les datasets de films IMDB.
    
    Fusionne les donnees de title.basics et title.ratings,
    filtre les films uniquement, et gere les valeurs manquantes.
    """
    
    def __init__(
        self, 
        df_basics: pd.DataFrame, 
        df_ratings: pd.DataFrame, 
        resultats_analyse: Optional[Dict] = None
    ):
        """
        Initialise le nettoyeur de dataset.
        
        Args:
            df_basics: DataFrame contenant les informations de base des titres
            df_ratings: DataFrame contenant les ratings
            resultats_analyse: Resultats de l'analyse des valeurs manquantes (optionnel)
        """
        self.df_basics = df_basics
        self.df_ratings = df_ratings
        self.resultats_analyse = resultats_analyse or {}
        self.df_nettoye: Optional[pd.DataFrame] = None
    
    @staticmethod
    def _afficher_titre(titre: str) -> None:
        """Affiche un titre formate."""
        print(f"\n{SEPARATEUR}")
        print(titre)
        print(SEPARATEUR)
    
    def analyser_valeurs_manquantes(self, df: pd.DataFrame) -> Dict:
        """
        Analyse toutes les colonnes qui ont des valeurs manquantes.
        
        Args:
            df: DataFrame a analyser
        
        Returns:
            Dictionnaire avec les resultats de l'analyse
        """
        self._afficher_titre("ANALYSE DES VALEURS MANQUANTES")
        
        valeurs_manquantes = df.isnull().sum()
        pourcentage = (valeurs_manquantes / len(df)) * 100
        
        resultats = {}
        colonnes_avec_manquantes = []
        
        print(f"\nTotal de lignes: {len(df):,}")
        print(f"Total de colonnes: {len(df.columns)}\n")
        print("Colonnes avec valeurs manquantes:")
        print("-" * 60)
        
        for col in df.columns:
            nb_manquantes = valeurs_manquantes[col]
            if nb_manquantes > 0:
                pct = pourcentage[col]
                colonnes_avec_manquantes.append(col)
                resultats[col] = {
                    "nombre_manquantes": int(nb_manquantes),
                    "pourcentage": float(pct)
                }
                print(f"  - {col}: {nb_manquantes:,} valeurs manquantes ({pct:.2f}%)")
        
        if not colonnes_avec_manquantes:
            print("  Aucune valeur manquante!")
        
        print(f"{SEPARATEUR}\n")
        resultats["colonnes_avec_manquantes"] = colonnes_avec_manquantes
        return resultats
    
    def _convertir_types_numeriques(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Convertit les colonnes numeriques en types appropries.
        
        Args:
            df: DataFrame a convertir
        
        Returns:
            DataFrame avec types convertis
        """
        df_converted = df.copy()
        
        for col in COLONNES_NUMERIQUES:
            if col in df_converted.columns:
                df_converted[col] = pd.to_numeric(df_converted[col], errors='coerce')
        
        return df_converted
    
    def _remplacer_valeurs_numeriques(
        self, 
        df: pd.DataFrame, 
        colonnes_a_exclure: List[str],
        fonction_stat: str
    ) -> pd.DataFrame:
        """
        Remplace les valeurs manquantes numeriques par une statistique.
        
        Args:
            df: DataFrame a nettoyer
            colonnes_a_exclure: Colonnes a exclure
            fonction_stat: 'mean' ou 'median'
        
        Returns:
            DataFrame nettoye
        """
        df_nettoye = df.copy()
        colonnes_numeriques = [
            col for col in df_nettoye.select_dtypes(include=['number']).columns
            if col not in colonnes_a_exclure
        ]
        
        for col in colonnes_numeriques:
            nb_manquantes = df_nettoye[col].isnull().sum()
            if nb_manquantes > 0:
                valeur = getattr(df_nettoye[col], fonction_stat)()
                df_nettoye[col].fillna(valeur, inplace=True)
                print(f"  - {col}: {nb_manquantes:,} valeurs remplacees par la {fonction_stat} ({valeur:.2f})")
        
        return df_nettoye
    
    def _remplacer_valeurs_categorielles(
        self, 
        df: pd.DataFrame, 
        colonnes_a_exclure: List[str]
    ) -> pd.DataFrame:
        """
        Remplace les valeurs manquantes categorielles par le mode.
        
        Args:
            df: DataFrame a nettoyer
            colonnes_a_exclure: Colonnes a exclure
        
        Returns:
            DataFrame nettoye
        """
        df_nettoye = df.copy()
        colonnes_categorielles = [
            col for col in df_nettoye.columns
            if col not in colonnes_a_exclure and df_nettoye[col].dtype == 'object'
        ]
        
        for col in colonnes_categorielles:
            nb_manquantes = df_nettoye[col].isnull().sum()
            if nb_manquantes > 0:
                mode_values = df_nettoye[col].mode()
                mode = mode_values[0] if not mode_values.empty else "Inconnu"
                df_nettoye[col].fillna(mode, inplace=True)
                print(f"  - {col}: {nb_manquantes:,} valeurs remplacees par le mode ({mode})")
        
        return df_nettoye
    
    def nettoyer_valeurs_manquantes(
        self, 
        df: pd.DataFrame, 
        methode: str = "supprimer", 
        colonnes_a_exclure: Optional[List[str]] = None
    ) -> pd.DataFrame:
        """
        Nettoie les valeurs manquantes du DataFrame.
        
        Methodes disponibles:
        - "supprimer": Supprime les lignes avec valeurs manquantes
        - "remplacer_moyenne": Remplace par la moyenne (colonnes numeriques)
        - "remplacer_median": Remplace par la mediane (colonnes numeriques)
        - "remplacer_mode": Remplace par le mode (colonnes categorielles)
        
        Args:
            df: DataFrame a nettoyer
            methode: Methode de nettoyage (defaut: "supprimer")
            colonnes_a_exclure: Liste des colonnes a exclure du nettoyage
        
        Returns:
            DataFrame nettoye
        """
        if colonnes_a_exclure is None:
            colonnes_a_exclure = COLONNES_A_EXCLURE_PAR_DEFAUT.copy()
        
        self._afficher_titre(f"NETTOYAGE DES VALEURS MANQUANTES (methode: {methode})")
        if colonnes_a_exclure:
            print(f"Colonnes exclues du nettoyage: {', '.join(colonnes_a_exclure)}")
        
        df_nettoye = df.copy()
        avant = len(df_nettoye)
        print(f"\nAvant nettoyage: {avant:,} lignes")
        
        if methode == "supprimer":
            colonnes_a_verifier = [
                col for col in df_nettoye.columns 
                if col not in colonnes_a_exclure
            ]
            df_nettoye = df_nettoye.dropna(subset=colonnes_a_verifier)
        
        elif methode == "remplacer_moyenne":
            df_nettoye = self._remplacer_valeurs_numeriques(
                df_nettoye, colonnes_a_exclure, "mean"
            )
        
        elif methode == "remplacer_median":
            df_nettoye = self._remplacer_valeurs_numeriques(
                df_nettoye, colonnes_a_exclure, "median"
            )
        
        elif methode == "remplacer_mode":
            df_nettoye = self._remplacer_valeurs_categorielles(
                df_nettoye, colonnes_a_exclure
            )
        
        else:
            raise ValueError(f"Methode inconnue: {methode}")
        
        apres = len(df_nettoye)
        print(f"Apres nettoyage: {apres:,} lignes")
        print(f"Lignes supprimees: {avant - apres:,}")
        print(f"{SEPARATEUR}\n")
        
        return df_nettoye
    
    def _filtrer_films(self) -> pd.DataFrame:
        """Filtre uniquement les films (titleType == 'movie')."""
        print("[ETAPE 1] Filtrage des films (titleType == 'movie')...")
        df_films = self.df_basics[self.df_basics['titleType'] == 'movie'].copy()
        print(f"  [OK] {len(df_films):,} films trouves\n")
        return df_films
    
    def _fusionner_ratings(self, df_films: pd.DataFrame) -> pd.DataFrame:
        """Fusionne les films avec les ratings."""
        print("[ETAPE 2] Fusion avec les ratings...")
        df_fusionne = pd.merge(df_films, self.df_ratings, on='tconst', how='inner')
        print(f"  [OK] {len(df_fusionne):,} films avec ratings\n")
        return df_fusionne
    
    def _filtrer_annees_valides(self, df: pd.DataFrame) -> pd.DataFrame:
        """Filtre les films avec des annees valides."""
        print(f"[ETAPE 4] Filtrage des annees valides ({ANNEE_MIN}-{ANNEE_MAX})...")
        avant = len(df)
        df_filtre = df[
            (df['startYear'] >= ANNEE_MIN) & 
            (df['startYear'] <= ANNEE_MAX)
        ].copy()
        print(f"  [OK] {len(df_filtre):,} films avec annees valides ({avant - len(df_filtre):,} supprimes)\n")
        return df_filtre
    
    def nettoyer_complet(self) -> pd.DataFrame:
        """
        Nettoie completement le dataset.
        
        Effectue les operations suivantes:
        - Filtre uniquement les films (titleType == 'movie')
        - Fusionne avec les ratings sur 'tconst'
        - Convertit les types de donnees
        - Filtre les annees valides
        - Gere les valeurs manquantes
        
        Returns:
            DataFrame nettoye et fusionne
        """
        self._afficher_titre("NETTOYAGE COMPLET DU DATASET")
        
        # 1. Filtrer uniquement les films
        df_films = self._filtrer_films()
        
        # 2. Fusionner avec les ratings
        df_fusionne = self._fusionner_ratings(df_films)
        
        # 3. Convertir les types numeriques
        print("[ETAPE 3] Conversion des types de donnees...")
        df_fusionne = self._convertir_types_numeriques(df_fusionne)
        print("  [OK] Types convertis\n")
        
        # 4. Filtrer les annees valides
        df_fusionne = self._filtrer_annees_valides(df_fusionne)
        
        # 5. Analyser les valeurs manquantes
        print("[ETAPE 5] Analyse des valeurs manquantes...")
        self.analyser_valeurs_manquantes(df_fusionne)
        
        # 6. Nettoyer les valeurs manquantes
        print("[ETAPE 6] Nettoyage des valeurs manquantes...")
        df_fusionne = self.nettoyer_valeurs_manquantes(
            df_fusionne, 
            methode="supprimer",
            colonnes_a_exclure=COLONNES_A_EXCLURE_PAR_DEFAUT
        )
        
        # Stocker le DataFrame nettoye
        self.df_nettoye = df_fusionne
        
        print("[OK] Nettoyage termine!")
        print(f"Dataset final: {len(df_fusionne):,} lignes x {len(df_fusionne.columns)} colonnes\n")
        
        return df_fusionne
    
    def sauvegarder_fichier_propre(
        self, 
        chemin_fichier: str, 
        nom_fichier: str = "dataset_nettoye.csv"
    ) -> Optional[str]:
        """
        Sauvegarde le dataset nettoye dans un fichier CSV propre.
        
        Args:
            chemin_fichier: Dossier ou sauvegarder le fichier
            nom_fichier: Nom du fichier (defaut: "dataset_nettoye.csv")
        
        Returns:
            Chemin complet du fichier sauvegarde ou None en cas d'erreur
        """
        if self.df_nettoye is None:
            print("[ERREUR] Aucun dataset nettoye. Appelez d'abord nettoyer_complet()")
            return None
        
        # Creer le dossier si necessaire
        os.makedirs(chemin_fichier, exist_ok=True)
        
        # Chemin complet
        chemin_complet = os.path.join(chemin_fichier, nom_fichier)
        
        # Sauvegarder
        print(f"\n[INFO] Sauvegarde du fichier propre...")
        print(f"  Chemin: {chemin_complet}")
        
        try:
            self.df_nettoye.to_csv(chemin_complet, index=False, encoding='utf-8')
            print(f"  [OK] Fichier sauvegarde avec succes!")
            print(f"  Taille: {len(self.df_nettoye):,} lignes x {len(self.df_nettoye.columns)} colonnes")
            print()
            return chemin_complet
        except Exception as e:
            print(f"  [ERREUR] Impossible de sauvegarder: {e}")
            return None


def main():
    """Fonction principale pour l'execution du script."""
    import sys
    
    # Ajouter le repertoire racine du projet au PYTHONPATH
    fichier_actuel = Path(__file__).resolve()
    projet_root = fichier_actuel.parent.parent.parent
    if str(projet_root) not in sys.path:
        sys.path.insert(0, str(projet_root))
    
    from app.data.explorer_les_donnees import ExplorerLesDonnees
    
    # Chemins
    datasets_path = str(fichier_actuel.parent / "imdb_datasets")
    output_path = datasets_path  # Sauvegarder dans imdb_datasets
    
    print(SEPARATEUR)
    print("NETTOYAGE ET FUSION DES DONNEES IMDB")
    print(SEPARATEUR)
    print(f"\nDossier des datasets: {datasets_path}\n")
    
    # 1. Charger les donnees
    print("[ETAPE 1] Chargement des donnees...")
    explorateur = ExplorerLesDonnees(datasets_path)
    explorateur.charger_csv_en_dataframes()
    
    # 2. Recuperer les DataFrames necessaires
    df_basics = explorateur.get_dataframe("title.basics")
    df_ratings = explorateur.get_dataframe("title.ratings")
    
    if df_basics is None or df_ratings is None:
        print("\n[ERREUR] Impossible de charger les datasets necessaires")
        print(f"  - title.basics: {'OK' if df_basics is not None else 'MANQUANT'}")
        print(f"  - title.ratings: {'OK' if df_ratings is not None else 'MANQUANT'}")
        sys.exit(1)
    
    # 3. Analyser les valeurs manquantes
    print("\n[ETAPE 2] Analyse des valeurs manquantes...")
    resultats_analyse = explorateur.analyser_valeurs_manquantes()
    
    # 4. Creer le nettoyeur et nettoyer
    print("\n[ETAPE 3] Nettoyage du dataset...")
    nettoyeur = NettoyerDataset(df_basics, df_ratings, resultats_analyse)
    df_nettoye = nettoyeur.nettoyer_complet()
    
    # 5. Sauvegarder le fichier propre
    print("\n[ETAPE 4] Sauvegarde du fichier propre...")
    chemin_fichier = nettoyeur.sauvegarder_fichier_propre(
        chemin_fichier=output_path,
        nom_fichier="dataset_nettoye.csv"
    )
    
    if chemin_fichier:
        print(f"\n{SEPARATEUR}")
        print("SUCCES!")
        print(SEPARATEUR)
        print(f"Fichier cree: {chemin_fichier}")
        print(f"Lignes: {len(df_nettoye):,}")
        print(f"Colonnes: {len(df_nettoye.columns)}")
        print(f"{SEPARATEUR}\n")
    else:
        print("\n[ERREUR] Echec de la sauvegarde")
        sys.exit(1)


if __name__ == "__main__":
    main()
