# Usiamo una versione leggera di Python ufficiale
FROM python:3.11-slim

# Impostiamo la cartella di lavoro dentro il container
WORKDIR /app

# Copiamo il file delle librerie
COPY requirements.txt .

# Installiamo le librerie (senza salvare file temporanei per risparmiare spazio)
RUN pip install --no-cache-dir -r requirements.txt

# Copiamo lo script Python dentro il container
COPY bot.py .

# Diciamo al container cosa fare appena si accende: avviare il bot
CMD ["python", "-u", "bot.py"]