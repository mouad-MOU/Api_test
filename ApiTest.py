import os

# Configurazione del progetto completo (FastAPI + Docker + Git)
progetto_finale = {
    # 1. Elenco delle dipendenze Python necessarie
    "requirements.txt": """fastapi==0.110.0
uvicorn==0.28.0
pydantic==2.6.4
""",

    # 2. Configurazione Dockerfile per containerizzare l'applicazione sulla porta 8000
    "Dockerfile": """FROM python:3.11-slim
WORKDIR /code
COPY ./requirements.txt /code/requirements.txt
RUN pip install --no-cache-dir --upgrade -r /code/requirements.txt
COPY ./app /code/app
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
""",

    # 3. File .gitignore per escludere file inutili dal caricamento su GitHub
    ".gitignore": """__pycache__/
*.pyc
*.pyo
*.pyd
.pytest_cache/
venv/
.venv/
env/
.docker
""",

    "app/__init__.py": "",

    # 4. Database simulato in memoria con i dati speculari all'immagine d'esempio
    "app/database.py": """aeroporti = [
    {"id": 1, "codice": "MXP", "citta": "Milano"},
    {"id": 2, "codice": "BGY", "citta": "Bergamo"},
    {"id": 3, "codice": "FCO", "citta": "Roma"},
    {"id": 4, "codice": "LIN", "citta": "Milano"},
    {"id": 5, "codice": "JFK", "citta": "New York"},
    {"id": 6, "codice": "LHR", "citta": "Londra"}
]
""",

    # 5. Logica principale delle rotte dell'API REST
    "app/main.py": """from fastapi import FastAPI, HTTPException, Header, Depends, Query
from pydantic import BaseModel
from app.database import aeroporti

app = FastAPI(title="API Gestione Aeroporti")

# Chiave statica per simulare un sistema di autenticazione ed autorizzazione
API_KEY_SEGRETA = "mio-token-segreto"

# Schema di validazione per l'inserimento di nuovi dati (POST)
class AeroportoInput(BaseModel):
    codice: str
    citta: str

# Funzione middleware per proteggere gli entrypoint POST e DELETE
async def verifica_autenticazione(x_api_key: str = Header(None)):
    if x_api_key != API_KEY_SEGRETA:
        raise HTTPException(status_code=401, detail="Non autorizzato. API Key mancante o errata.")
    return x_api_key

# --- ROTTE RICHIESTE DALL'ESERCIZIO ---

# 1. GET /aeroporti -> Restituisce gli aeroporti con il risultato "paginato"
@app.get("/aeroporti")
def get_aeroporti(page: int = Query(1, ge=1), size: int = Query(5, ge=1)):
    start_index = (page - 1) * size
    end_index = page * size
    risultati_paginati = aeroporti[start_index:end_index]
    
    pagine_totali = (len(aeroporti) + size - 1) // size

    # Struttura JSON che risponde ai requisiti della traccia
    return {
        "page": page,
        "size ": size,        # Spazio mantenuto per conformità all'esempio fornito
        "total": pagine_totali,
        "data": risultati_paginati # Qui dentro comparirà la lista ordinata [ {...}, {...} ]
    }

# 2. GET /aeroporti/<ID> -> Restituisce un singolo aeroporto tramite il suo ID numerico
@app.get("/aeroporti/{aeroporto_id}")
def get_aeroporto_by_id(aeroporto_id: int):
    for a in aeroporti:
        if a["id"] == aeroporto_id:
            return a
    raise HTTPException(status_code=404, detail="Aeroporto non trovato.")

# 3. POST /aeroporti -> Crea un aeroporto (Protetto da autenticazione)
@app.post("/aeroporti", status_code=201)
def create_aeroporto(aeroporto: AeroportoInput, auth=Depends(verifica_autenticazione)):
    codice_inserito = aeroporto.codice.upper()
    
    # Evita duplicati dello stesso codice IATA
    if any(a["codice"] == codice_inserito for a in aeroporti):
        raise HTTPException(status_code=409, detail="Un aeroporto con questo codice esiste già.")
    
    # Autoincremento dell'ID numerico progressivo
    nuovo_id = max([a["id"] for a in aeroporti]) + 1 if aeroporti else 1
    
    nuovo_aeroporto = {
        "id": nuovo_id,
        "codice": codice_inserito,
        "citta": aeroporto.citta
    }
    aeroporti.append(nuovo_aeroporto)
    return nuovo_aeroporto

# 4. DELETE /aeroporto/<ID> -> Rimuove un aeroporto (Protetto da autenticazione)
@app.delete("/aeroporto/{aeroporto_id}")
def delete_aeroporto(aeroporto_id: int, auth=Depends(verifica_autenticazione)):
    for index, a in enumerate(aeroporti):
        if a["id"] == aeroporto_id:
            rimosso = aeroporti.pop(index)
            return {"messaggio": "Aeroporto rimosso con successo", "aeroporto": rimosso}
    raise HTTPException(status_code=404, detail="Aeroporto non trovato.")
"""
}

print("Generazione dei file di progetto in corso...")

# Scrittura fisica dei file all interno della cartella di VS Code
for percorso, contenuto in progetto_finale.items():
    cartella = os.path.dirname(percorso)
    if cartella and not os.path.exists(cartella):
        os.makedirs(cartella)
    
    with open(percorso, "w", encoding="utf-8") as f:
        f.write(contenuto)
    print(f"File generato con successo: {percorso}")

print("\n[PROGETTO PRONTO!] Esegui ora i comandi Git o Docker nel tuo terminale.")