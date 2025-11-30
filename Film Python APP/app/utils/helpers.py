"""
Fonctions utilitaires pour l'application.
"""

import pandas as pd
import numpy as np
from typing import Dict


def convertir_film_en_dict(row: pd.Series) -> Dict:
    """
    Convertit une ligne de DataFrame en dictionnaire JSON-friendly.
    
    Args:
        row: Ligne de DataFrame pandas
        
    Returns:
        Dictionnaire avec les types convertis pour JSON
    """
    film_dict = row.to_dict()
    
    # Convertir les types non serialisables
    for key, value in film_dict.items():
        if pd.isna(value):
            film_dict[key] = None
        elif isinstance(value, (np.integer, np.int64)):
            film_dict[key] = int(value)
        elif isinstance(value, (np.floating, np.float64)):
            film_dict[key] = float(value)
        elif isinstance(value, np.bool_):
            film_dict[key] = bool(value)
        elif isinstance(value, pd.Timestamp):
            film_dict[key] = value.isoformat()
    
    return film_dict

