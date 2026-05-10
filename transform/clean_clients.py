import pandas as pd
import re
from datetime import date
from utils.logger import logger

def transform_clients(df: pd.DataFrame) -> pd.DataFrame:
    initial_count = len(df)
    
    # R1 - Déduplication (sur l'email)
    df['email_norm'] = df['email'].str.lower().str.strip()
    df['date_inscription'] = pd.to_datetime(df['date_inscription'], errors='coerce')
    df = df.sort_values('date_inscription').drop_duplicates(subset=['email_norm'], keep='last')
    logger.info(f"[TRANSFORM] R1 Clients : {initial_count - len(df)} profils clients en doublon supprimés")
    
    # R2 - Sexe chaotique
    mapping_sexe = {
        'm': 'm', 'f': 'f', '1': 'm', '0': 'f', 
        'homme': 'm', 'femme': 'f', 'male': 'm', 'female': 'f', 'h': 'm'
    }
    df['sexe'] = df['sexe'].str.lower().str.strip().map(mapping_sexe).fillna('inconnu')
    logger.info("[TRANSFORM] R2 Clients : Formats de sexe harmonisés ('m', 'f' ou 'inconnu')")
    
    # R3 - Dates de naissance (Calcul des âges impossibles)
    df['date_naissance'] = pd.to_datetime(df['date_naissance'], errors='coerce')
    today = pd.Timestamp(date.today())
    df['age'] = (today - df['date_naissance']).dt.days // 365
    
    # Identifier les âges hors limites (< 16 ou > 100)
    masque_age_invalide = (df['age'] < 16) | (df['age'] > 100)
    invalides_age = masque_age_invalide.sum()
    df.loc[masque_age_invalide, 'date_naissance'] = pd.NaT
    logger.info(f"[TRANSFORM] R3 Clients : {invalides_age} dates de naissance impossibles (âge < 16 ou > 100) effacées")
    
    # R4 - Validation des emails avec Regex
    pattern_email = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
    masque_emails_invalides = ~df['email_norm'].str.match(pattern_email, na=False)
    nb_emails_invalides = masque_emails_invalides.sum()
    df.loc[masque_emails_invalides, 'email'] = None
    logger.info(f"[TRANSFORM] R4 Clients : {nb_emails_invalides} emails invalides vidés (Regex non respectée)")
    
    # Tranches d'âge pour la dimension
    df['tranche_age'] = pd.cut(
        df['age'].fillna(0), 
        bins=[0, 15, 24, 34, 44, 54, 64, 200], 
        labels=['<16', '16-24', '25-34', '35-44', '45-54', '55-64', '65+']
    )
    
    df = df.drop(columns=['email_norm', 'age'])
    logger.info(f"[TRANSFORM] BILAN CLIENTS : {initial_count} -> {len(df)} lignes prêtes")
    
    return df