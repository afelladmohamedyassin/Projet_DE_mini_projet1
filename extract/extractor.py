import pandas as pd
import json
from utils.logger import logger

def extract_commandes(filepath: str) -> pd.DataFrame:
    """
    Extrait les commandes depuis le fichier CSV source.
    Retourne le DataFrame brut avec toutes les colonnes en texte (str).
    """
    df = pd.read_csv(filepath, encoding='utf-8', dtype=str)
    logger.info(f"[EXTRACT] Commandes : {len(df)} lignes extraites depuis {filepath}")
    return df

def extract_produits(filepath: str) -> pd.DataFrame:
    """
    Extrait les produits depuis le fichier JSON.
    """
    with open(filepath, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    df = pd.DataFrame(data['produits'])
    logger.info(f"[EXTRACT] Produits : {len(df)} lignes extraites depuis {filepath}")
    return df

def extract_clients(filepath: str) -> pd.DataFrame:
    """
    Extrait les clients depuis le fichier CSV source.
    Retourne le DataFrame brut avec toutes les colonnes en texte (str).
    """
    df = pd.read_csv(filepath, encoding='utf-8', dtype=str)
    logger.info(f"[EXTRACT] Clients : {len(df)} lignes extraites depuis {filepath}")
    return df

def extract_regions(filepath: str) -> pd.DataFrame:
    """
    Extrait le référentiel des régions marocaines depuis le fichier CSV source.
    """
    df = pd.read_csv(filepath, encoding='utf-8', dtype=str)
    logger.info(f"[EXTRACT] Régions : {len(df)} lignes extraites depuis {filepath}")
    return df