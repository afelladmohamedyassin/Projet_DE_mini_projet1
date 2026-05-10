import pandas as pd
from sqlalchemy import create_engine
from config.settings import DATABASE_URI
from utils.logger import logger

def get_engine():
    """Création du moteur de connexion basé sur config/settings.py"""
    return create_engine(DATABASE_URI)

def charger_dimension(df: pd.DataFrame, table_name: str, engine, schema='dwh_mexora'):
    """Charge une table de dimension avec la stratégie Replace."""
    try:
        df.to_sql(name=table_name, con=engine, schema=schema, if_exists='replace', index=False, method='multi', chunksize=1000)
        logger.info(f"[LOAD] {table_name} : {len(df)} lignes chargées avec succès")
    except Exception as e:
        logger.error(f"[LOAD ERROR] Erreur lors du chargement de {table_name}: {e}")
        raise

def charger_faits(df: pd.DataFrame, table_name: str, engine, schema='dwh_mexora'):
    """Charge la table de faits."""
    try:
        df.to_sql(name=table_name, con=engine, schema=schema, if_exists='append', index=False, method='multi', chunksize=5000)
        logger.info(f"[LOAD] {table_name} : {len(df)} lignes chargées avec succès")
    except Exception as e:
        logger.error(f"[LOAD ERROR] Erreur lors du chargement des faits {table_name}: {e}")
        raise