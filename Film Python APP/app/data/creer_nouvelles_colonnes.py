"""
Classe pour creer des colonnes derivees et enrichir le dataset.
"""

import pandas as pd
import os
from typing import Optional, Callable
from pathlib import Path
from datetime import datetime


# Constantes
COLONNES_NUMERIQUES = ['startYear', 'runtimeMinutes', 'averageRating', 'numVotes']
COLONNES_ORIGINALES = [
    'tconst', 'titleType', 'primaryTitle', 'originalTitle', 
    'isAdult', 'startYear', 'endYear', 'runtimeMinutes', 
    'genres', 'averageRating', 'numVotes'
]

# Seuils pour les categories
SEUIL_DUREE_COURT = 60
SEUIL_DUREE_LONG = 120
SEUIL_NOTE_EXCELLENT = 8.5
SEUIL_NOTE_BON = 7.0
SEUIL_NOTE_MOYEN = 5.5
SEUIL_VOTES_TRES_POPULAIRE = 10000
SEUIL_VOTES_POPULAIRE = 1000
SEUIL_VOTES_MOYEN = 100
SEUIL_ANNEE_ANCIEN = 1950
SEUIL_ANNEE_CLASSIQUE = 1980
SEUIL_ANNEE_MODERNE = 2000


class CreerNouvellesColonnes:
    """
    Classe pour creer des colonnes derivees a partir des donnees existantes.
    
    Ajoute des colonnes calculees comme la decennie, les genres separes, etc.
    Peut charger directement depuis dataset_nettoye.csv ou recevoir un DataFrame.
    """
    
    def __init__(self, df: Optional[pd.DataFrame] = None, chemin_fichier: Optional[str] = None):
        """
        Initialise le createur de colonnes.
        
        Args:
            df: DataFrame a enrichir (optionnel si chemin_fichier est fourni)
            chemin_fichier: Chemin vers le fichier CSV a charger (optionnel si df est fourni)
                          Si None, cherche dataset_nettoye.csv dans imdb_datasets
        """
        if df is not None:
            self.df = df.copy()
        elif chemin_fichier is not None:
            self.df = self._charger_fichier(chemin_fichier)
        else:
            # Par defaut, charger dataset_nettoye.csv depuis imdb_datasets
            self.df = self._charger_dataset_nettoye()
    
    @staticmethod
    def _charger_fichier(chemin_fichier: str) -> pd.DataFrame:
        """
        Charge un fichier CSV.
        
        Args:
            chemin_fichier: Chemin vers le fichier CSV
        
        Returns:
            DataFrame charge
        """
        if not os.path.exists(chemin_fichier):
            raise FileNotFoundError(f"Le fichier {chemin_fichier} n'existe pas")
        
        print(f"[INFO] Chargement du fichier: {chemin_fichier}")
        df = pd.read_csv(chemin_fichier, low_memory=False)
        print(f"  [OK] {len(df):,} lignes chargees")
        return df
    
    @staticmethod
    def _charger_dataset_nettoye() -> pd.DataFrame:
        """
        Charge dataset_nettoye.csv depuis imdb_datasets.
        
        Returns:
            DataFrame charge
        """
        fichier_actuel = Path(__file__).resolve()
        chemin_dataset = fichier_actuel.parent / "imdb_datasets" / "dataset_nettoye.csv"
        
        if not chemin_dataset.exists():
            raise FileNotFoundError(
                f"Le fichier dataset_nettoye.csv n'existe pas dans {chemin_dataset.parent}. "
                "Veuillez d'abord executer nettoyer_dataset.py pour creer le fichier."
            )
        
        print(f"[INFO] Chargement de dataset_nettoye.csv depuis {chemin_dataset.parent}")
        df = pd.read_csv(chemin_dataset, low_memory=False)
        print(f"  [OK] {len(df):,} lignes chargees")
        return df
    
    def _convertir_types_numeriques(self) -> None:
        """Convertit les colonnes numeriques au bon type."""
        for col in COLONNES_NUMERIQUES:
            if col in self.df.columns:
                self.df[col] = pd.to_numeric(self.df[col], errors='coerce')
    
    def _creer_colonnes_temporelles(self) -> None:
        """Cree les colonnes derivees liees au temps."""
        if 'startYear' not in self.df.columns:
            return
        
        # Decennie
        self.df['decennie'] = (self.df['startYear'] // 10) * 10
        print("  - Colonne 'decennie' creee")
        
        # Age du film
        annee_actuelle = datetime.now().year
        self.df['age_film'] = annee_actuelle - self.df['startYear']
        print("  - Colonne 'age_film' creee")
        
        # Periode
        self.df['periode'] = self.df['startYear'].apply(self._categoriser_periode)
        print("  - Colonne 'periode' creee")
    
    def _creer_colonnes_genres(self) -> None:
        """Cree les colonnes derivees liees aux genres."""
        if 'genres' not in self.df.columns:
            return
        
        # Formater genres
        self.df['genres'] = self.df['genres'].astype(str).replace('nan', '')
        print("  - Colonne 'genres' formatee")
        
        # Nombre de genres
        self.df['nombre_genres'] = self.df['genres'].apply(self._compter_genres)
        print("  - Colonne 'nombre_genres' creee")
        
        # Premier genre
        self.df['premier_genre'] = self.df['genres'].apply(self._extraire_premier_genre)
        print("  - Colonne 'premier_genre' creee")
    
    def _creer_colonnes_duree(self) -> None:
        """Cree les colonnes derivees liees a la duree."""
        if 'runtimeMinutes' not in self.df.columns:
            return
        
        # Categorie de duree
        self.df['categorie_duree'] = self.df['runtimeMinutes'].apply(self._categoriser_duree)
        print("  - Colonne 'categorie_duree' creee")
        
        # Duree en heures
        self.df['duree_heures'] = self.df['runtimeMinutes'] / 60
        print("  - Colonne 'duree_heures' creee")
    
    def _creer_colonnes_notation(self) -> None:
        """Cree les colonnes derivees liees a la notation."""
        if 'averageRating' not in self.df.columns:
            return
        
        # Categorie de note
        self.df['categorie_note'] = self.df['averageRating'].apply(self._categoriser_note)
        print("  - Colonne 'categorie_note' creee")
        
        # Note normalisee sur 100
        self.df['note_sur_100'] = self.df['averageRating'] * 10
        print("  - Colonne 'note_sur_100' creee")
    
    def _creer_colonnes_popularite(self) -> None:
        """Cree les colonnes derivees liees a la popularite."""
        if 'numVotes' not in self.df.columns:
            return
        
        self.df['popularite'] = self.df['numVotes'].apply(self._categoriser_popularite)
        print("  - Colonne 'popularite' creee")
    
    def _creer_colonnes_utilitaires(self) -> None:
        """Cree les colonnes utilitaires."""
        if 'primaryTitle' in self.df.columns:
            self.df['titre_majuscules'] = self.df['primaryTitle'].str.upper()
            print("  - Colonne 'titre_majuscules' creee")
    
    # Fonctions de categorisation
    @staticmethod
    def _compter_genres(genres: str) -> int:
        """Compte le nombre de genres."""
        if not genres or genres == 'nan' or genres == '':
            return 0
        return len(str(genres).split(','))
    
    @staticmethod
    def _extraire_premier_genre(genres: str) -> str:
        """Extrait le premier genre de la liste."""
        if not genres or genres == 'nan' or genres == '':
            return 'Inconnu'
        return str(genres).split(',')[0].strip()
    
    @staticmethod
    def _categoriser_duree(duree: float) -> str:
        """Categorise la duree du film."""
        if pd.isna(duree):
            return 'Inconnu'
        elif duree < SEUIL_DUREE_COURT:
            return 'Court metrage'
        elif duree < SEUIL_DUREE_LONG:
            return 'Moyen metrage'
        else:
            return 'Long metrage'
    
    @staticmethod
    def _categoriser_note(note: float) -> str:
        """Categorise la note du film."""
        if pd.isna(note):
            return 'Inconnu'
        elif note >= SEUIL_NOTE_EXCELLENT:
            return 'Excellent'
        elif note >= SEUIL_NOTE_BON:
            return 'Bon'
        elif note >= SEUIL_NOTE_MOYEN:
            return 'Moyen'
        else:
            return 'Faible'
    
    @staticmethod
    def _categoriser_popularite(votes: int) -> str:
        """Categorise la popularite du film."""
        if pd.isna(votes):
            return 'Inconnu'
        elif votes >= SEUIL_VOTES_TRES_POPULAIRE:
            return 'Tres populaire'
        elif votes >= SEUIL_VOTES_POPULAIRE:
            return 'Populaire'
        elif votes >= SEUIL_VOTES_MOYEN:
            return 'Moyennement populaire'
        else:
            return 'Peu populaire'
    
    @staticmethod
    def _categoriser_periode(annee: float) -> str:
        """Categorise la periode du film."""
        if pd.isna(annee):
            return 'Inconnu'
        elif annee < SEUIL_ANNEE_ANCIEN:
            return 'Ancien'
        elif annee < SEUIL_ANNEE_CLASSIQUE:
            return 'Classique'
        elif annee < SEUIL_ANNEE_MODERNE:
            return 'Moderne'
        else:
            return 'Recent'
    
    def creer_toutes_colonnes(self) -> pd.DataFrame:
        """
        Cree toutes les colonnes derivees.
        
        Returns:
            DataFrame enrichi avec les nouvelles colonnes
        """
        print("[INFO] Creation des colonnes derivees...")
        
        # Convertir les types numeriques
        self._convertir_types_numeriques()
        
        # Creer les colonnes par categorie
        self._creer_colonnes_temporelles()
        self._creer_colonnes_genres()
        self._creer_colonnes_duree()
        self._creer_colonnes_notation()
        self._creer_colonnes_popularite()
        self._creer_colonnes_utilitaires()
        
        print(f"[OK] Dataset enrichi avec {len(self.df):,} lignes")
        
        return self.df
    
    def sauvegarder_fichier_enrichi(
        self, 
        chemin_fichier: Optional[str] = None,
        nom_fichier: str = "dataset_enrichi.csv"
    ) -> Optional[str]:
        """
        Sauvegarde le dataset enrichi dans un fichier CSV.
        
        Args:
            chemin_fichier: Dossier ou sauvegarder le fichier. 
                          Si None, sauvegarde dans imdb_datasets
            nom_fichier: Nom du fichier (defaut: "dataset_enrichi.csv")
        
        Returns:
            Chemin complet du fichier sauvegarde ou None en cas d'erreur
        """
        if self.df is None or self.df.empty:
            print("[ERREUR] Aucun dataset a sauvegarder. Appelez d'abord creer_toutes_colonnes()")
            return None
        
        # Determiner le chemin de sauvegarde
        if chemin_fichier is None:
            fichier_actuel = Path(__file__).resolve()
            chemin_fichier = str(fichier_actuel.parent / "imdb_datasets")
        
        # Creer le dossier si necessaire
        os.makedirs(chemin_fichier, exist_ok=True)
        
        # Chemin complet
        chemin_complet = os.path.join(chemin_fichier, nom_fichier)
        
        # Sauvegarder
        print(f"\n[INFO] Sauvegarde du fichier enrichi...")
        print(f"  Chemin: {chemin_complet}")
        
        try:
            self.df.to_csv(chemin_complet, index=False, encoding='utf-8')
            print(f"  [OK] Fichier sauvegarde avec succes!")
            print(f"  Taille: {len(self.df):,} lignes x {len(self.df.columns)} colonnes")
            print(f"  Colonnes: {', '.join(self.df.columns)}")
            print()
            return chemin_complet
        except Exception as e:
            print(f"  [ERREUR] Impossible de sauvegarder: {e}")
            return None
    
    @classmethod
    def depuis_dataset_nettoye(cls) -> 'CreerNouvellesColonnes':
        """
        Methode de classe pour creer une instance en chargeant dataset_nettoye.csv.
        
        Returns:
            Instance de CreerNouvellesColonnes avec les donnees chargees
        """
        return cls(chemin_fichier=None)


def main():
    """Fonction principale pour l'execution du script."""
    import sys
    
    # Ajouter le repertoire racine du projet au PYTHONPATH
    fichier_actuel = Path(__file__).resolve()
    projet_root = fichier_actuel.parent.parent.parent
    if str(projet_root) not in sys.path:
        sys.path.insert(0, str(projet_root))
    
    SEPARATEUR = "=" * 60
    
    print(SEPARATEUR)
    print("CREATION DES COLONNES DERIVEES")
    print(SEPARATEUR)
    print()
    
    # 1. Charger dataset_nettoye.csv et creer les colonnes
    print("[ETAPE 1] Chargement et enrichissement du dataset...")
    createur = CreerNouvellesColonnes()
    df_enrichi = createur.creer_toutes_colonnes()
    
    # 2. Sauvegarder le fichier enrichi
    print("\n[ETAPE 2] Sauvegarde du fichier enrichi...")
    chemin_fichier = createur.sauvegarder_fichier_enrichi()
    
    if chemin_fichier:
        # Colonnes originales vs nouvelles
        colonnes_nouvelles = [
            col for col in df_enrichi.columns 
            if col not in COLONNES_ORIGINALES
        ]
        
        print(f"\n{SEPARATEUR}")
        print("SUCCES!")
        print(SEPARATEUR)
        print(f"Fichier cree: {chemin_fichier}")
        print(f"Lignes: {len(df_enrichi):,}")
        print(f"Colonnes: {len(df_enrichi.columns)} ({len(COLONNES_ORIGINALES)} originales + {len(colonnes_nouvelles)} nouvelles)")
        print(f"\nColonnes ajoutees:")
        for i, col in enumerate(colonnes_nouvelles, 1):
            print(f"  {i}. {col}")
        print(f"{SEPARATEUR}\n")
    else:
        print("\n[ERREUR] Echec de la sauvegarde")
        sys.exit(1)


if __name__ == "__main__":
    main()
