import pandas as pd
from utils.logger import logger

def transform_produits(df: pd.DataFrame) -> pd.DataFrame:
    """
    Applique l'ensemble des règles de nettoyage sur les produits Mexora.
    """
    initial = len(df)
    
    # R1 - Harmonisation de la casse pour les catégories (ex: 'electronique' -> 'Electronique')
    df['categorie'] = df['categorie'].str.strip().str.capitalize()
    logger.info(f"[TRANSFORM] R1 Produits : Casse des catégories harmonisée")
    
    # R2 - Traitement des prix_catalogue manquants (null)
    nb_prix_nuls = df['prix_catalogue'].isna().sum()
    df['prix_catalogue'] = pd.to_numeric(df['prix_catalogue'], errors='coerce').fillna(0.0)
    logger.info(f"[TRANSFORM] R2 Produits : {nb_prix_nuls} prix manquants remplacés par 0.0")
    
    # Vérification des produits inactifs (actif == False)
    # Nous les gardons dans le DataFrame pour la gestion de l'historique SCD Type 2
    nb_inactifs = (~df['actif'].astype(bool)).sum()
    logger.info(f"[TRANSFORM] Produits : {nb_inactifs} produits inactifs conservés pour historique (SCD)")
    
    logger.info(f"[TRANSFORM] Produits : {initial} lignes prêtes")
    
    return df