# 🐦 Vogelbeobachtungen – Ferienhaus Tagebuch

Eine mobile-optimierte Web-App für iPhone zum Erfassen und Auswerten von Vogelbeobachtungen.

---

## 🚀 Deployment auf Streamlit Community Cloud (kostenlos, 24/7)

### Schritt 1: GitHub Repository anlegen

1. Gehe zu [github.com](https://github.com) → **New repository**
2. Name z.B. `vogelbeobachtungen`
3. **Public** oder Private (beide funktionieren)
4. Lade folgende Dateien hoch:
   - `app.py`
   - `requirements.txt`
   - `beobachtungen.csv`
   - `.gitignore`

### Schritt 2: Streamlit Community Cloud

1. Gehe zu [share.streamlit.io](https://share.streamlit.io)
2. Mit GitHub-Account einloggen
3. **New app** → dein Repository auswählen → `app.py` als Main file
4. **Deploy!**

### Schritt 3: Secrets konfigurieren

In der Streamlit Cloud App:
1. Klicke auf **⋮ (drei Punkte)** → **Settings** → **Secrets**
2. Füge ein (Inhalt aus `secrets.toml.template` anpassen):

```toml
password = "MeinSicheresPasswort123"
email_recipient = "familie@beispiel.de"
gmail_token = '''
{
  "token": "ya29.xxxxx",
  "refresh_token": "1//xxxxx",
  "client_id": "xxxxx.apps.googleusercontent.com",
  "client_secret": "xxxxx"
}
'''
```

---

## 🔑 Gmail OAuth Token einrichten

Da du bereits OAuth für ein anderes Projekt hast, kannst du das Token direkt übertragen:

### Token aus bestehendem Projekt übernehmen

In deinem bestehenden Python-Projekt ist meist eine `token.json` oder ähnliche Datei vorhanden. Deren Inhalt brauchst du als JSON-String.

### Neues Token generieren (falls nötig)

1. Gehe zur [Google Cloud Console](https://console.cloud.google.com)
2. Dein Projekt → **APIs & Services** → **Gmail API** aktivieren
3. **Credentials** → OAuth 2.0 Client → `credentials.json` herunterladen
4. Führe einmalig aus:

```python
from google_auth_oauthlib.flow import InstalledAppFlow
from google.oauth2.credentials import Credentials
import json

SCOPES = ["https://www.googleapis.com/auth/gmail.send"]
flow = InstalledAppFlow.from_client_secrets_file("credentials.json", SCOPES)
creds = flow.run_local_server(port=0)

# Token ausgeben → in Streamlit Secrets einfügen
print(json.dumps({
    "token": creds.token,
    "refresh_token": creds.refresh_token,
    "client_id": creds.client_id,
    "client_secret": creds.client_secret
}))
```

---

## 💾 Datenspeicherung

Die App speichert alle Beobachtungen in `beobachtungen.csv` direkt im GitHub-Repository.

**Wichtig:** Streamlit Community Cloud persistiert Dateien zwischen Neustarts NICHT dauerhaft. 

**Lösung:** Die CSV-Datei regelmäßig über den **"⬇️ Als CSV herunterladen"** Button sichern, oder auf dem VPS deployen (dort bleibt die Datei erhalten).

### Alternative: VPS bei Hostinger

```bash
# Auf dem VPS:
pip install streamlit pandas plotly google-auth google-auth-oauthlib google-api-python-client
streamlit run app.py --server.port 8501 --server.address 0.0.0.0
```

Dann mit `nginx` als Reverse Proxy und `screen`/`tmux` oder `systemd` im Hintergrund laufen lassen.

---

## 📅 Monatlicher Auto-Bericht

Für automatische monatliche E-Mails ohne eigenen Server:

1. Gehe zu [cron-job.org](https://cron-job.org) (kostenlos)
2. Neuen Job erstellen: URL = `https://deine-app.streamlit.app/?auto_report=1`
3. Zeitplan: 1. jeden Monat, 08:00 Uhr

---

## 📱 Features

- ✅ Passwortschutz
- ✅ Vogelart & Ort mit Freitexteingabe + Dropdown (aus bisherigen Einträgen)
- ✅ Datum (Standard: heute, beliebig änderbar)
- ✅ Notizfeld
- ✅ Filterliste aller Beobachtungen
- ✅ Statistik-Charts (Häufigkeit, Monatsverlauf, Orte)
- ✅ Benutzerdefinierte Berichte (Filter nach Art/Ort/Datum)
- ✅ Download als HTML & CSV
- ✅ E-Mail-Versand via Gmail OAuth
- ✅ Mobile-optimiert für iPhone
