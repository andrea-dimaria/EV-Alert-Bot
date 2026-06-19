# 🚗 EV-Bonus Alert Bot: MASE Scraper & Notification System
Un microservizio sviluppato in Python e containerizzato con Docker per il monitoraggio in tempo reale dei fondi residui del Bonus Veicoli Elettrici sul portale istituzionale del Ministero dell'Ambiente e della Sicurezza Energetica (MASE).

Il bot bypassa le limitazioni di alerting nativo del portale, interrogando proattivamente le API pubbliche e inviando notifiche push asincrone tramite Telegram nel momento esatto in cui si liberano dei fondi (es. annullamento di voucher).

# 🎯 Il Problema
Il portale per l'erogazione del Bonus Veicoli Elettrici non fornisce sistemi di notifica (webhook o email) per avvisare gli utenti quando il plafond si aggiorna in seguito a rinunce o ricalcoli. L'utente medio è costretto a ricaricare manualmente la pagina web, perdendo l'opportunità di inserire la pratica tempestivamente non appena si libera del credito.

# 🛠️ La Soluzione e Architettura
Questo progetto risolve il problema automatizzando il processo tramite un approccio di Polling Dinamico.

- API Parsing: Estrazione dati strutturati (JSON) da endpoint non documentati del portale.

- Anti-Scraping / WAF Evasion: Implementazione di un sistema di Jittering (rumore stocastico) nel calcolo del delay tra le richieste HTTP (media di 60s ± casualità) per simulare comportamento umano ed evadere i blocchi IP da parte di Cloudflare/Akamai.

- Gestione Errori: Gestione resiliente dei timeout e degli HTTP 5xx Status Code, con tracciamento dello stato di "Up/Down" dell'API per non saturare i log di alert in caso di manutenzione prolungata del sito.

- Alerting Intelligente: Notifica Telegram generata e inoltrata solo se il delta calcolato rispetto all'ultima lettura valida (Delta Plafond / Delta Voucher) è diverso da zero.

- Persistenza Dati: Utilizzo di pandas per salvare uno storico strutturato in CSV, implementato con logiche di sovrascrittura intelligente per mantenere puliti i log in assenza di variazioni orarie.

# ⚙️ Stack Tecnologico
- Linguaggio: Python 3.11

- Librerie core: requests (HTTP Networking), pandas (Data manipulation)

- Infrastruttura: Docker & Docker Compose (Containerizzazione)

- Notifiche: Telegram Bot API

- Deployment Target: Server Linux / NAS (es. TrueNAS)

# 🚀 Setup e Installazione (Deploy con Docker)
Il progetto è progettato per essere plug-and-play su qualsiasi ambiente che supporti Docker.

1. Clonare la repository
  ```Bash
  git clone https://github.com/andrea-dimaria/EV-Alert-Bot.git
  cd EV-Alert-Bot
```
2. Configurare le Credenziali
Aprire il file bot.py e inserire le proprie credenziali Telegram:

```Python
  TELEGRAM_TOKEN = "INSERISCI_IL_TUO_TOKEN_QUI"
  CHAT_ID = "INSERISCI_IL_TUO_CHAT_ID_QUI"
```
(Nota: Per ottenere Token e Chat ID, interagire con @BotFather e @userinfobot su Telegram).

3. Deploy
Eseguire il comando di build e avvio in background:

```Bash
  docker compose up -d --build
```
Il file docker-compose.yml è già configurato per:

- Montare un volume persistente (./data:/app/data) per i file CSV.

- Sincronizzare la timezone su Europe/Rome.

- Gestire la Log Rotation di Docker (max 3 file da 10MB) per preservare l'integrità del disco host.

# 📝 Struttura del Progetto
```Plaintext
├── bot.py                  # Logica core dell'applicazione
├── requirements.txt        # Dipendenze Python
├── Dockerfile              # Ricetta per la build dell'immagine
├── docker-compose.yml      # Orchestrazione del container e dei volumi
└── data/                   # Directory montata per la persistenza dei log CSV
```

Disclaimer: Questo progetto è stato sviluppato a scopo educativo e personale. Non è inteso per compiere attacchi DDoS o per alterare il normale funzionamento dell'infrastruttura governativa.
