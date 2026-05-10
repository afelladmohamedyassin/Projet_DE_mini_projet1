import pandas as pd
from datetime import timedelta
from utils.logger import logger

def build_dim_temps(date_debut: str, date_fin: str) -> pd.DataFrame:
    """
    Génère la dimension temporelle complète entre deux dates.
    Inclut les jours fériés marocains et les périodes de Ramadan.
    """
    dates = pd.date_range(start=date_debut, end=date_fin, freq='D')
    
    # Jours fériés marocains (fixes)
    feries_maroc = [
        '2024-01-01', '2024-01-11', '2024-05-01', '2024-07-30', 
        '2024-08-14', '2024-08-20', '2024-08-21', '2024-11-06', '2024-11-18'
    ]
    
    # Périodes Ramadan 2022-2025 (approximatif pour l'exercice)
    ramadan_periodes = [
        ('2022-04-02', '2022-05-01'),
        ('2023-03-22', '2023-04-20'),
        ('2024-03-10', '2024-04-09'),
        ('2025-02-28', '2025-03-29')
    ]
    
    df = pd.DataFrame({
        'id_date': dates.strftime('%Y%m%d').astype(int),
        'date_complete': dates,
        'jour': dates.day,
        'mois': dates.month,
        'trimestre': dates.quarter,
        'annee': dates.year,
        'semaine': dates.isocalendar().week,
        'libelle_jour': dates.strftime('%A'),
        'libelle_mois': dates.strftime('%B'),
        'est_weekend': dates.dayofweek >= 5,
        'est_ferie_maroc': dates.strftime('%Y-%m-%d').isin(feries_maroc)
    })
    
    # Calcul de la période de Ramadan
    df['periode_ramadan'] = False
    for debut, fin in ramadan_periodes:
        masque = (df['date_complete'] >= debut) & (df['date_complete'] <= fin)
        df.loc[masque, 'periode_ramadan'] = True
        
    logger.info(f"[TRANSFORM] Dim Temps : Dimension temporelle générée avec {len(df)} jours")
    
    return df[['id_date', 'jour', 'mois', 'trimestre', 'annee', 'semaine', 
               'libelle_jour', 'libelle_mois', 'est_weekend', 'est_ferie_maroc', 'periode_ramadan']]

def calculer_segments_clients(df_clients: pd.DataFrame, df_commandes: pd.DataFrame) -> pd.DataFrame:
    """
    Calcule le segment client (Gold/Silver/Bronze) basé sur le CA cumulé 
    des 12 derniers mois et l'ajoute au DataFrame des clients.
    """
    # Pour s'assurer que ça marche avec nos données de test, on prend la date max des commandes comme "Aujourd'hui"
    date_max_commandes = df_commandes['date_commande'].max()
    date_limite = date_max_commandes - timedelta(days=365)
    
    # Filtrer les commandes validées sur les 12 derniers mois
    df_recents = df_commandes[
        (df_commandes['date_commande'] >= date_limite) & 
        (df_commandes['statut'] == 'livré')
    ].copy()
    
    # Calcul du CA (montant_ttc = quantite * prix_unitaire)
    df_recents['montant_ttc'] = df_recents['quantite'] * df_recents['prix_unitaire']
    
    # Agréger par client
    ca_par_client = df_recents.groupby('id_client')['montant_ttc'].sum().reset_index()
    ca_par_client.columns = ['id_client', 'ca_12m']
    
    def segmenter(ca):
        if ca >= 15000: return 'Gold'
        elif ca >= 5000: return 'Silver'
        else: return 'Bronze'
        
    ca_par_client['segment_client'] = ca_par_client['ca_12m'].apply(segmenter)
    
    # Fusionner le segment calculé avec le dataframe principal des clients
    df_finaux = df_clients.merge(ca_par_client[['id_client', 'segment_client']], on='id_client', how='left')
    
    # Les clients sans achats récents passent en Bronze par défaut
    df_finaux['segment_client'] = df_finaux['segment_client'].fillna('Bronze')
    
    logger.info(f"[TRANSFORM] Segments Clients : Calcul des segments Gold/Silver/Bronze terminé")
    
    return df_finaux