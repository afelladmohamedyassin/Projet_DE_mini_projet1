import pandas as pd
from utils.logger import logger

def transform_commandes(df: pd.DataFrame, df_regions: pd.DataFrame) -> pd.DataFrame:
    """
    Nettoie les commandes et logue précisément chaque modification.
    """
    initial_count = len(df)
    
    # Correction du nom de colonne si le générateur a utilisé l'anglais
    if 'date_delivery' in df.columns:
        df = df.rename(columns={'date_delivery': 'date_livraison'})
        logger.info("[TRANSFORM] Colonne 'date_delivery' renommée en 'date_livraison'")

    # R1 - Doublons strictes
    df = df.drop_duplicates(subset=['id_commande'], keep='last')
    lignes_r1 = initial_count - len(df)
    logger.info(f"[TRANSFORM] R1 : {lignes_r1} doublons d'id_commande supprimés")

    # R2 - Standardisation des dates
    df['date_commande'] = pd.to_datetime(df['date_commande'], format='mixed', dayfirst=True, errors='coerce')
    dates_invalides = df['date_commande'].isna().sum()
    df = df.dropna(subset=['date_commande'])
    logger.info(f"[TRANSFORM] R2 : {dates_invalides} lignes avec dates de commande illisibles supprimées")

    # R3 - Harmonisation des villes
    # On crée un dictionnaire de correspondance basé sur le fichier régions (tout en minuscules)
    villes_officielles = df_regions['nom_ville_standard'].dropna().unique()
    mapping_villes = {ville.lower(): ville for ville in villes_officielles}
    # Ajout des fautes de frappe intentionnelles du mock data
    mapping_villes.update({'tng': 'Tanger', 'tnja': 'Tanger', 'casa': 'Casablanca', 'kech': 'Marrakech'})
    
    df['ville_livraison'] = df['ville_livraison'].str.strip().str.lower()
    villes_avant = df['ville_livraison'].copy()
    df['ville_livraison'] = df['ville_livraison'].map(mapping_villes).fillna('Non renseignée')
    villes_corrigees = (villes_avant != df['ville_livraison'].str.lower()).sum()
    logger.info(f"[TRANSFORM] R3 : {villes_corrigees} noms de villes erronés ont été harmonisés")

    # R4 - Standardisation des statuts
    mapping_statuts = {
        'livré': 'livré', 'livre': 'livré', 'LIVRE': 'livré', 'DONE': 'livré',
        'annulé': 'annulé', 'annule': 'annulé', 'KO': 'annulé',
        'en_cours': 'en_cours', 'OK': 'en_cours',
        'retourné': 'retourné', 'retourne': 'retourné'
    }
    df['statut'] = df['statut'].replace(mapping_statuts)
    invalides = ~df['statut'].isin(['livré', 'annulé', 'en_cours', 'retourné'])
    nb_statuts_invalides = invalides.sum()
    df.loc[invalides, 'statut'] = 'inconnu'
    logger.warning(f"[TRANSFORM] R4 : {nb_statuts_invalides} statuts non-standards remplacés par 'inconnu'")

    # R5 - Quantités négatives ou nulles
    avant_qte = len(df)
    df['quantite'] = pd.to_numeric(df['quantite'], errors='coerce').fillna(0)
    df = df[df['quantite'] > 0]
    logger.info(f"[TRANSFORM] R5 : {avant_qte - len(df)} lignes avec quantité <= 0 supprimées")

    # R6 - Prix unitaires à 0 (commandes test)
    avant_prix = len(df)
    df['prix_unitaire'] = pd.to_numeric(df['prix_unitaire'], errors='coerce').fillna(0)
    df = df[df['prix_unitaire'] > 0]
    logger.info(f"[TRANSFORM] R6 : {avant_prix - len(df)} commandes test (prix = 0) supprimées")

    # R7 - Livreurs manquants
    nb_livreurs_manquants = df['id_livreur'].isna().sum()
    df['id_livreur'] = df['id_livreur'].fillna('-1')
    logger.info(f"[TRANSFORM] R7 : {nb_livreurs_manquants} valeurs d'id_livreur manquantes remplacées par '-1'")

    total_supprime = initial_count - len(df)
    logger.info(f"[TRANSFORM] BILAN COMMANDES : {initial_count} -> {len(df)} lignes (Total supprimé : {total_supprime})")
    
    return df