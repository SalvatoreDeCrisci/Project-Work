# Dashboard Azienda Agricola

## Setup

1. Crea virtual environment:
```
python -m venv venv
```

2. Attiva il venv:

Windows:
```
venv\Scripts\activate
```

Mac/Linux:
```
source venv/bin/activate
```

3. Installa dipendenze:
```
pip install -r requirements.txt
```

## Esecuzione

1. Prima genera i dati:
```
python simulatore_dati.py
```

2. Poi avvia la dashboard:
```
python dashboard.py
```

3. Apri il browser su http://127.0.0.1:8050
