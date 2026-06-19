import requests
import pandas as pd
from pandas.errors import EmptyDataError
from datetime import datetime
import os
import time
import random

URL_PLAFOND = "https://www.bonusveicolielettrici.mase.gov.it/veicolielettriciBeneficiario/api/unsecured/plafond"
URL_GRAFICO = "https://www.bonusveicolielettrici.mase.gov.it/veicolielettriciBeneficiario/api/unsecured/grafico"
FILE_NAME = "/app/data/storico_bonus_veicoli.csv"
TEMPO_ATTESA_MINUTI = 5

TELEGRAM_TOKEN = "YOUR_BOT_TOKEN"
CHAT_ID = "YOUR_CHAT_TOKEN"

sito_online = True

def invia_messaggio_telegram(messaggio):
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    payload = {
        "chat_id": CHAT_ID,
        "text": messaggio,
        "parse_mode": "HTML"
    }
    try:
        requests.post(url, json=payload, timeout=10)
    except Exception as e:
        print(f"Errore nell'invio del messaggio Telegram: {e}")

def fetch_api_data():
    global sito_online
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
    try:
        res_p = requests.get(URL_PLAFOND, headers=headers, timeout=15)
        res_p.raise_for_status()
        res_g = requests.get(URL_GRAFICO, headers=headers, timeout=15)
        res_g.raise_for_status()

        res_p = res_p.json()
        res_g = res_g.json()

        if not sito_online:
            invia_messaggio_telegram("✅ <b>API di nuovo ONLINE!</b> Il bot ha ripreso a comunicare con il Ministero.")
            sito_online = True 
        
        return {
            "data_rilevazione": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "totale": res_p.get('totalePlafond', 0),
            "usato": float(res_p.get('totalePlafond', 0)) - float(res_p.get('residuoPlafond', 0)),
            "residuo": res_p.get('residuoPlafond', 0),
            "voucher_totali": res_g.get('totaleVoucher', 0),
            "voucher_validati": res_g.get('totaleVoucherValidati', 0),
            "voucher_non_validati": res_g.get('totaleVoucherNonValidati', 0),
        }
    except requests.exceptions.RequestException as e:
        if sito_online:
            msg_errore = f"⚠️ <b>ATTENZIONE: Errore API</b> ⚠️\nIl bot non riesce a comunicare con il sito del Ministero.\n\n<i>Dettaglio tecnico: {e}</i>"
            invia_messaggio_telegram(msg_errore)
            sito_online = False 
            
        print(f"Errore fetch: {e}")
        return None

def controllo_periodico():
    print(f"[{datetime.now().strftime('%H:%M:%S')}] Esecuzione controllo...")
    nuovo_dato = fetch_api_data()
    if not nuovo_dato: return

    file_esiste = os.path.exists(FILE_NAME)
    file_vuoto = file_esiste and os.stat(FILE_NAME).st_size == 0

    # Variabile di controllo per evitare salvataggi inutili o errori
    salva_su_disco = False 

    if file_esiste and not file_vuoto:
        try:
            df_storico = pd.read_csv(FILE_NAME)
            ultimo_dato = df_storico.iloc[-1].to_dict()
            
            campi_da_monitorare = ['residuo', 'usato', 'voucher_validati', 'voucher_non_validati'] 
            
            variazioni_testo = ""
            variazioni = False 
            
            for campo in campi_da_monitorare:
                if campo in nuovo_dato and campo in ultimo_dato:
                    diff = float(nuovo_dato[campo]) - float(ultimo_dato[campo])
                    diff = round(diff, 2)
                    if diff != 0:
                        segno = "+" if diff > 0 else ""
                        variazioni_testo += f"• <b>{campo.upper()}:</b> {segno}{diff}\n"
                        variazioni = True 
            
            if variazioni:
                msg = f"🚨 <b>VARIAZIONE BONUS RILEVATA</b> 🚨\n\n{variazioni_testo}\n<i>Residuo attuale: {nuovo_dato['residuo']} €</i>"
                print("Trovate variazioni. Invio notifica Telegram...")
                invia_messaggio_telegram(msg)
            else:
                print("Nessuna variazione nei dati.")
                
            data_ultima_riga = str(ultimo_dato['data_rilevazione']).split()[0]
            data_oggi = nuovo_dato['data_rilevazione'].split()[0]
            nuovo_giorno = (data_ultima_riga != data_oggi)
            
            if variazioni or nuovo_giorno:
                df_aggiornato = pd.concat([df_storico, pd.DataFrame([nuovo_dato])], ignore_index=True)
                salva_su_disco = True
            
        except EmptyDataError:
            df_aggiornato = pd.DataFrame([nuovo_dato])
            salva_su_disco = True
    else:
        df_aggiornato = pd.DataFrame([nuovo_dato])
        salva_su_disco = True
        invia_messaggio_telegram("✅ Bot avviato e primo salvataggio completato!")

    # Salviamo il file solo se c'è qualcosa di nuovo
    if salva_su_disco:
        df_aggiornato.to_csv(FILE_NAME, index=False)

def calcola_attesa_dinamica():
    """
    Polling continuo aggressivo ma sicuro per evitare il blocco IP.
    Target: ~60 secondi medi.
    """
    secondi_base = 60
    jitter = random.randint(-15, 30)
    attesa_finale_secondi = secondi_base + jitter
    
    print(f"Prossimo controllo tra {attesa_finale_secondi} secondi.")
    return attesa_finale_secondi

if __name__ == "__main__":
    print("Bot avviato con schedulazione dinamica. In attesa di variazioni...")
    
    while True:
        controllo_periodico()
        secondi_di_attesa = calcola_attesa_dinamica()
        time.sleep(secondi_di_attesa)