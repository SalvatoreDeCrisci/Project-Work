# Simulatore di dati per azienda agricola cerealicola
# Genera dati ambientali e di produzione per una azienda in Emilia-Romagna

import numpy as np
import pandas as pd
from datetime import datetime, timedelta
import random

# Impostazione seed per riproducibilita
np.random.seed(42)
random.seed(42)

# --- CONFIGURAZIONE AZIENDA ---

# Dati aziendali di base
NOME_AZIENDA = "Azienda Agricola AgriTech"
LOCALITA = "Ferrara, Emilia-Romagna"
SUPERFICIE_TOTALE = 150  # ettari

# Distribuzione superficie per coltura (in ettari)
COLTURE = {
    'grano_tenero': 45,
    'grano_duro': 35,
    'mais': 40,
    'orzo': 30
}

# Periodo di simulazione
ANNO_INIZIO = 2021
ANNO_FINE = 2024
ANNI = list(range(ANNO_INIZIO, ANNO_FINE + 1))


# --- PARAMETRI AGRONOMICI ---

# Resa media per ettaro (quintali/ha) e deviazione standard
RESE_MEDIE = {
    'grano_tenero': {'media': 65, 'std': 8},
    'grano_duro': {'media': 55, 'std': 7},
    'mais': {'media': 110, 'std': 15},
    'orzo': {'media': 60, 'std': 6}
}

# Prezzi medi di vendita (euro/quintale) e variabilita
PREZZI_MEDI = {
    'grano_tenero': {'media': 28, 'std': 4},
    'grano_duro': {'media': 35, 'std': 5},
    'mais': {'media': 22, 'std': 3},
    'orzo': {'media': 24, 'std': 3}
}

# Costi di produzione per ettaro (euro/ha)
COSTI_ETTARO = {
    'grano_tenero': {'sementi': 120, 'fertilizzanti': 280, 'fitosanitari': 90, 'lavorazioni': 350, 'raccolta': 150},
    'grano_duro': {'sementi': 140, 'fertilizzanti': 260, 'fitosanitari': 85, 'lavorazioni': 340, 'raccolta': 145},
    'mais': {'sementi': 250, 'fertilizzanti': 380, 'fitosanitari': 120, 'lavorazioni': 400, 'raccolta': 180},
    'orzo': {'sementi': 100, 'fertilizzanti': 240, 'fitosanitari': 70, 'lavorazioni': 320, 'raccolta': 140}
}


# --- FUNZIONI DI GENERAZIONE DATI ---

def genera_dati_meteo_mensili(anno):
    """
    Genera dati meteo mensili per un anno.
    I valori sono basati su medie climatiche della zona di Ferrara.
    """
    
    # Temperature medie mensili tipiche per Ferrara (gradi Celsius)
    temp_medie_base = [3, 5, 10, 14, 19, 23, 25, 25, 21, 15, 9, 4]
    
    # Precipitazioni medie mensili (mm)
    precip_medie_base = [45, 40, 55, 65, 70, 60, 45, 55, 70, 85, 75, 55]
    
    # Umidita media mensile (%)
    umidita_media_base = [85, 80, 75, 72, 70, 68, 65, 68, 72, 78, 82, 85]
    
    dati_meteo = []
    
    for mese in range(1, 13):
        idx = mese - 1
        
        # Aggiungo variabilita casuale ai dati base
        temperatura = temp_medie_base[idx] + np.random.normal(0, 2)
        precipitazioni = max(0, precip_medie_base[idx] + np.random.normal(0, 15))
        umidita = min(100, max(40, umidita_media_base[idx] + np.random.normal(0, 5)))
        
        # Giorni di gelo (solo mesi freddi)
        if mese in [1, 2, 3, 11, 12]:
            giorni_gelo = max(0, int(np.random.normal(8, 3)))
        else:
            giorni_gelo = 0
        
        # Ore di sole stimate
        ore_sole_base = [90, 110, 150, 180, 230, 270, 300, 280, 210, 150, 100, 80]
        ore_sole = max(50, ore_sole_base[idx] + np.random.normal(0, 20))
        
        dati_meteo.append({
            'anno': anno,
            'mese': mese,
            'temperatura_media': round(temperatura, 1),
            'precipitazioni_mm': round(precipitazioni, 1),
            'umidita_percentuale': round(umidita, 1),
            'giorni_gelo': giorni_gelo,
            'ore_sole': round(ore_sole, 0)
        })
    
    return dati_meteo


def calcola_fattore_meteo(dati_meteo_anno, coltura):
    """
    Calcola un fattore di correzione della resa basato sulle condizioni meteo.
    Il fattore varia tra 0.7 (condizioni pessime) e 1.2 (condizioni ottimali).
    """
    
    # Periodi critici per ogni coltura (mesi)
    periodi_critici = {
        'grano_tenero': [4, 5, 6],      # aprile-giugno
        'grano_duro': [4, 5, 6],        # aprile-giugno
        'mais': [6, 7, 8],              # giugno-agosto
        'orzo': [4, 5]                  # aprile-maggio
    }
    
    mesi_critici = periodi_critici[coltura]
    
    # Filtro dati meteo per i mesi critici
    dati_critici = [m for m in dati_meteo_anno if m['mese'] in mesi_critici]
    
    if not dati_critici:
        return 1.0
    
    # Calcolo medie del periodo critico
    precip_media = np.mean([m['precipitazioni_mm'] for m in dati_critici])
    temp_media = np.mean([m['temperatura_media'] for m in dati_critici])
    
    fattore = 1.0
    
    # Penalizzo per siccita o eccesso pioggia
    if precip_media < 40:
        fattore -= 0.15
    elif precip_media > 100:
        fattore -= 0.10
    
    # Penalizzo per temperature estreme
    if coltura == 'mais' and temp_media > 28:
        fattore -= 0.10
    elif coltura in ['grano_tenero', 'grano_duro'] and temp_media < 12:
        fattore -= 0.08
    
    # Aggiungo componente casuale
    fattore += np.random.normal(0, 0.05)
    
    return max(0.7, min(1.2, fattore))


def genera_dati_produzione(anno, dati_meteo_anno):
    """
    Genera i dati di produzione per tutte le colture in un anno.
    """
    
    dati_produzione = []
    
    for coltura, ettari in COLTURE.items():
        # Calcolo fattore meteo
        fattore_meteo = calcola_fattore_meteo(dati_meteo_anno, coltura)
        
        # Calcolo resa con variabilita
        resa_base = RESE_MEDIE[coltura]['media']
        resa_std = RESE_MEDIE[coltura]['std']
        resa_ettaro = max(20, resa_base * fattore_meteo + np.random.normal(0, resa_std))
        
        # Produzione totale
        produzione_totale = resa_ettaro * ettari
        
        # Prezzo di vendita
        prezzo_base = PREZZI_MEDI[coltura]['media']
        prezzo_std = PREZZI_MEDI[coltura]['std']
        prezzo_vendita = max(15, prezzo_base + np.random.normal(0, prezzo_std))
        
        # Calcolo ricavi
        ricavo_totale = produzione_totale * prezzo_vendita
        
        # Calcolo costi
        costi = COSTI_ETTARO[coltura]
        costo_totale = sum(costi.values()) * ettari
        
        # Variazione casuale dei costi (es. aumento carburante, fertilizzanti)
        variazione_costi = np.random.uniform(0.95, 1.10)
        costo_totale = costo_totale * variazione_costi
        
        # Margine
        margine = ricavo_totale - costo_totale
        margine_ettaro = margine / ettari
        margine_percentuale = (margine / ricavo_totale) * 100 if ricavo_totale > 0 else 0
        
        dati_produzione.append({
            'anno': anno,
            'coltura': coltura,
            'superficie_ha': ettari,
            'resa_q_ha': round(resa_ettaro, 2),
            'produzione_totale_q': round(produzione_totale, 2),
            'prezzo_euro_q': round(prezzo_vendita, 2),
            'ricavo_totale_euro': round(ricavo_totale, 2),
            'costo_totale_euro': round(costo_totale, 2),
            'margine_euro': round(margine, 2),
            'margine_euro_ha': round(margine_ettaro, 2),
            'margine_percentuale': round(margine_percentuale, 2),
            'fattore_meteo': round(fattore_meteo, 3)
        })
    
    return dati_produzione


def genera_dettaglio_costi(anno):
    """
    Genera il dettaglio dei costi per ogni coltura.
    """
    
    dati_costi = []
    
    for coltura, ettari in COLTURE.items():
        costi_base = COSTI_ETTARO[coltura]
        
        # Applico variazione annuale
        variazione = np.random.uniform(0.95, 1.10)
        
        for voce, costo_unitario in costi_base.items():
            costo_effettivo = costo_unitario * variazione
            costo_totale = costo_effettivo * ettari
            
            dati_costi.append({
                'anno': anno,
                'coltura': coltura,
                'voce_costo': voce,
                'costo_euro_ha': round(costo_effettivo, 2),
                'costo_totale_euro': round(costo_totale, 2)
            })
    
    return dati_costi


def calcola_indicatori_aziendali(df_produzione):
    """
    Calcola indicatori aggregati a livello aziendale per anno.
    """
    
    indicatori = []
    
    for anno in df_produzione['anno'].unique():
        dati_anno = df_produzione[df_produzione['anno'] == anno]
        
        ricavo_totale = dati_anno['ricavo_totale_euro'].sum()
        costo_totale = dati_anno['costo_totale_euro'].sum()
        margine_totale = dati_anno['margine_euro'].sum()
        
        produzione_totale = dati_anno['produzione_totale_q'].sum()
        
        # Indicatori
        roi = (margine_totale / costo_totale) * 100 if costo_totale > 0 else 0
        ricavo_medio_ha = ricavo_totale / SUPERFICIE_TOTALE
        costo_medio_ha = costo_totale / SUPERFICIE_TOTALE
        margine_medio_ha = margine_totale / SUPERFICIE_TOTALE
        
        # Resa media ponderata
        resa_media_ponderata = 0
        for _, row in dati_anno.iterrows():
            peso = row['superficie_ha'] / SUPERFICIE_TOTALE
            resa_media_ponderata += row['resa_q_ha'] * peso
        
        indicatori.append({
            'anno': anno,
            'ricavo_totale_euro': round(ricavo_totale, 2),
            'costo_totale_euro': round(costo_totale, 2),
            'margine_totale_euro': round(margine_totale, 2),
            'produzione_totale_q': round(produzione_totale, 2),
            'roi_percentuale': round(roi, 2),
            'ricavo_medio_ha': round(ricavo_medio_ha, 2),
            'costo_medio_ha': round(costo_medio_ha, 2),
            'margine_medio_ha': round(margine_medio_ha, 2),
            'resa_media_ponderata_q_ha': round(resa_media_ponderata, 2)
        })
    
    return pd.DataFrame(indicatori)


# --- MAIN: GENERAZIONE DATI ---

def main():
    print(f"Simulatore Dati - {NOME_AZIENDA}")
    print(f"Localita: {LOCALITA}")
    print(f"Superficie totale: {SUPERFICIE_TOTALE} ha")
    print("-" * 50)
    
    # Liste per raccogliere tutti i dati
    tutti_dati_meteo = []
    tutti_dati_produzione = []
    tutti_dati_costi = []
    
    # Genero dati per ogni anno
    for anno in ANNI:
        print(f"Generazione dati anno {anno}...")
        
        # Dati meteo
        dati_meteo_anno = genera_dati_meteo_mensili(anno)
        tutti_dati_meteo.extend(dati_meteo_anno)
        
        # Dati produzione
        dati_prod_anno = genera_dati_produzione(anno, dati_meteo_anno)
        tutti_dati_produzione.extend(dati_prod_anno)
        
        # Dettaglio costi
        dati_costi_anno = genera_dettaglio_costi(anno)
        tutti_dati_costi.extend(dati_costi_anno)
    
    # Creo DataFrame
    df_meteo = pd.DataFrame(tutti_dati_meteo)
    df_produzione = pd.DataFrame(tutti_dati_produzione)
    df_costi = pd.DataFrame(tutti_dati_costi)
    
    # Calcolo indicatori aziendali
    df_indicatori = calcola_indicatori_aziendali(df_produzione)
    
    # Salvo su file CSV
    df_meteo.to_csv('dati_meteo.csv', index=False)
    df_produzione.to_csv('dati_produzione.csv', index=False)
    df_costi.to_csv('dati_costi.csv', index=False)
    df_indicatori.to_csv('indicatori_aziendali.csv', index=False)
    
    print("-" * 50)
    print("File generati:")
    print("- dati_meteo.csv")
    print("- dati_produzione.csv")
    print("- dati_costi.csv")
    print("- indicatori_aziendali.csv")
    
    # Stampo anteprima
    print("\n--- ANTEPRIMA DATI PRODUZIONE ---")
    print(df_produzione.to_string(index=False))
    
    print("\n--- INDICATORI AZIENDALI ---")
    print(df_indicatori.to_string(index=False))
    
    return df_meteo, df_produzione, df_costi, df_indicatori


if __name__ == "__main__":
    df_meteo, df_produzione, df_costi, df_indicatori = main()
