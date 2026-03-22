import streamlit as st
import pandas as pd
import os
import json
from datetime import date, datetime
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
import io
import base64
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
import plotly.express as px
import plotly.graph_objects as go

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="🐦 Vogelbeobachtungen",
    page_icon="🐦",
    layout="centered",
    initial_sidebar_state="collapsed"
)

# ── Custom CSS (mobile-first, iPhone optimized) ───────────────────────────────
st.markdown("""
<style>
  @import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@400;700&family=Lato:wght@300;400;700&display=swap');

  :root {
    --sage:    #6B8F71;
    --moss:    #3D5A45;
    --cream:   #F5F0E8;
    --warm:    #E8DCC8;
    --text:    #2C3E2D;
    --accent:  #C17F3E;
    --light:   #F9F6F0;
    --shadow:  rgba(61,90,69,0.12);
  }

  html, body, [data-testid="stAppViewContainer"] {
    background-color: var(--light) !important;
    font-family: 'Lato', sans-serif;
    color: var(--text);
  }

  /* Hide Streamlit branding */
  #MainMenu, footer, header { visibility: hidden; }
  [data-testid="stToolbar"] { display: none; }

  /* Main container */
  .block-container {
    padding: 1rem 1rem 4rem 1rem !important;
    max-width: 480px !important;
    margin: 0 auto !important;
  }

  /* Header */
  .app-header {
    text-align: center;
    padding: 2rem 1rem 1.5rem;
    background: linear-gradient(135deg, var(--moss) 0%, var(--sage) 100%);
    border-radius: 20px;
    margin-bottom: 1.5rem;
    box-shadow: 0 8px 32px var(--shadow);
  }
  .app-header h1 {
    font-family: 'Playfair Display', serif;
    color: var(--cream);
    font-size: 1.9rem;
    margin: 0;
    letter-spacing: -0.5px;
  }
  .app-header p {
    color: rgba(245,240,232,0.8);
    font-size: 0.85rem;
    margin: 0.3rem 0 0;
    font-weight: 300;
  }

  /* Cards */
  .card {
    background: white;
    border-radius: 16px;
    padding: 1.25rem;
    margin-bottom: 1rem;
    box-shadow: 0 2px 12px var(--shadow);
    border: 1px solid rgba(107,143,113,0.1);
  }
  .card-title {
    font-family: 'Playfair Display', serif;
    color: var(--moss);
    font-size: 1.1rem;
    margin-bottom: 1rem;
    display: flex;
    align-items: center;
    gap: 0.5rem;
  }

  /* Inputs */
  [data-testid="stTextInput"] input,
  [data-testid="stSelectbox"] select,
  [data-testid="stDateInput"] input {
    border-radius: 10px !important;
    border: 1.5px solid var(--warm) !important;
    background: var(--light) !important;
    font-size: 1rem !important;
    padding: 0.6rem 0.8rem !important;
    color: var(--text) !important;
    -webkit-appearance: none;
  }
  [data-testid="stTextInput"] input:focus,
  [data-testid="stSelectbox"] select:focus {
    border-color: var(--sage) !important;
    box-shadow: 0 0 0 3px rgba(107,143,113,0.15) !important;
  }

  /* Buttons */
  [data-testid="stButton"] button {
    border-radius: 12px !important;
    font-family: 'Lato', sans-serif !important;
    font-weight: 700 !important;
    letter-spacing: 0.3px !important;
    transition: all 0.2s ease !important;
    border: none !important;
    width: 100% !important;
    padding: 0.75rem !important;
    font-size: 1rem !important;
  }
  [data-testid="stButton"] button[kind="primary"] {
    background: linear-gradient(135deg, var(--moss), var(--sage)) !important;
    color: white !important;
    box-shadow: 0 4px 15px rgba(61,90,69,0.3) !important;
  }
  [data-testid="stButton"] button:active {
    transform: scale(0.98) !important;
  }

  /* Tabs */
  [data-testid="stTabs"] [data-baseweb="tab-list"] {
    background: var(--warm) !important;
    border-radius: 12px !important;
    padding: 4px !important;
    gap: 4px !important;
  }
  [data-testid="stTabs"] [data-baseweb="tab"] {
    border-radius: 9px !important;
    font-family: 'Lato', sans-serif !important;
    font-weight: 700 !important;
    font-size: 0.85rem !important;
    color: var(--moss) !important;
  }
  [data-testid="stTabs"] [aria-selected="true"] {
    background: white !important;
    color: var(--moss) !important;
    box-shadow: 0 1px 4px var(--shadow) !important;
  }

  /* Success/info messages */
  [data-testid="stSuccess"] {
    border-radius: 12px !important;
    border-left: 4px solid var(--sage) !important;
  }

  /* Observation list items */
  .obs-item {
    display: flex;
    align-items: flex-start;
    gap: 0.75rem;
    padding: 0.9rem;
    background: var(--light);
    border-radius: 12px;
    margin-bottom: 0.6rem;
    border-left: 3px solid var(--sage);
  }
  .obs-icon { font-size: 1.5rem; }
  .obs-name { font-weight: 700; font-size: 0.95rem; color: var(--moss); }
  .obs-meta { font-size: 0.78rem; color: #888; margin-top: 2px; }

  /* Stats badge */
  .stat-badge {
    display: inline-block;
    background: linear-gradient(135deg, var(--moss), var(--sage));
    color: white;
    border-radius: 20px;
    padding: 0.25rem 0.8rem;
    font-size: 0.8rem;
    font-weight: 700;
  }

  /* Login */
  .login-box {
    max-width: 340px;
    margin: 3rem auto;
    background: white;
    border-radius: 20px;
    padding: 2.5rem 2rem;
    box-shadow: 0 8px 32px var(--shadow);
    text-align: center;
  }
  .login-title {
    font-family: 'Playfair Display', serif;
    font-size: 1.6rem;
    color: var(--moss);
    margin-bottom: 0.3rem;
  }

  /* Scrollable table */
  [data-testid="stDataFrame"] {
    border-radius: 12px !important;
    overflow: hidden !important;
  }

  /* Bottom spacing for iPhone home bar */
  .bottom-spacer { height: 40px; }
</style>
""", unsafe_allow_html=True)

# ── Data paths ────────────────────────────────────────────────────────────────
DATA_FILE = "beobachtungen.csv"
COLUMNS   = ["datum", "vogelart", "ort", "notizen", "eingegeben_am"]

def load_data():
    if os.path.exists(DATA_FILE):
        df = pd.read_csv(DATA_FILE)
        for col in COLUMNS:
            if col not in df.columns:
                df[col] = ""
        return df
    return pd.DataFrame(columns=COLUMNS)

def save_data(df):
    df.to_csv(DATA_FILE, index=False)

def get_unique(df, col):
    vals = df[col].dropna().astype(str)
    vals = vals[vals.str.strip() != ""]
    return sorted(vals.unique().tolist())

# ── Password check ────────────────────────────────────────────────────────────
def check_password():
    if "authenticated" not in st.session_state:
        st.session_state.authenticated = False

    if st.session_state.authenticated:
        return True

    st.markdown("""
    <div class='login-box'>
      <div style='font-size:3rem;margin-bottom:0.5rem'>🐦</div>
      <div class='login-title'>Vogelbeobachtungen</div>
      <p style='color:#888;font-size:0.85rem;margin-bottom:1.5rem'>Ferienhaus Tagebuch</p>
    </div>
    """, unsafe_allow_html=True)

    with st.container():
        col1, col2, col3 = st.columns([1, 4, 1])
        with col2:
            pwd = st.text_input("Passwort", type="password", placeholder="🔒 Passwort eingeben")
            if st.button("Einloggen", type="primary"):
                correct = st.secrets.get("password", "vogel2024")
                if pwd == correct:
                    st.session_state.authenticated = True
                    st.rerun()
                else:
                    st.error("❌ Falsches Passwort")
    return False

# ── Gmail send (OAuth) ────────────────────────────────────────────────────────
def send_gmail(subject, body_html, attachment_bytes=None, attachment_name=None):
    """Send via Gmail API using stored OAuth token from st.secrets."""
    try:
        creds_info = json.loads(st.secrets.get("gmail_token", "{}"))
        if not creds_info:
            return False, "Kein Gmail-Token in Secrets hinterlegt."
        creds = Credentials(
            token=creds_info.get("token"),
            refresh_token=creds_info.get("refresh_token"),
            token_uri="https://oauth2.googleapis.com/token",
            client_id=creds_info.get("client_id"),
            client_secret=creds_info.get("client_secret"),
        )
        service = build("gmail", "v1", credentials=creds)
        recipient = st.secrets.get("email_recipient", "")
        if not recipient:
            return False, "Kein Empfänger in Secrets hinterlegt."

        msg = MIMEMultipart("mixed")
        msg["Subject"] = subject
        msg["From"]    = "me"
        msg["To"]      = recipient
        msg.attach(MIMEText(body_html, "html"))

        if attachment_bytes and attachment_name:
            part = MIMEBase("application", "octet-stream")
            part.set_payload(attachment_bytes)
            encoders.encode_base64(part)
            part.add_header("Content-Disposition", f'attachment; filename="{attachment_name}"')
            msg.attach(part)

        raw = base64.urlsafe_b64encode(msg.as_bytes()).decode()
        service.users().messages().send(userId="me", body={"raw": raw}).execute()
        return True, "✅ E-Mail erfolgreich gesendet!"
    except Exception as e:
        return False, f"Fehler: {e}"

# ── Report builder ────────────────────────────────────────────────────────────
def build_report_html(df, title="Vogelbeobachtungs-Bericht"):
    total    = len(df)
    arten    = df["vogelart"].nunique()
    orte     = df["ort"].nunique()
    top_art  = df["vogelart"].value_counts().idxmax() if total else "–"
    top_ort  = df["ort"].value_counts().idxmax() if total else "–"

    rows = ""
    for _, r in df.iterrows():
        rows += f"""
        <tr>
          <td>{r['datum']}</td>
          <td><strong>{r['vogelart']}</strong></td>
          <td>{r['ort']}</td>
          <td style='color:#666;font-size:0.9em'>{r.get('notizen','')}</td>
        </tr>"""

    return f"""
    <html><body style='font-family:Georgia,serif;max-width:600px;margin:0 auto;color:#2C3E2D;background:#f9f6f0;padding:20px'>
      <div style='background:linear-gradient(135deg,#3D5A45,#6B8F71);border-radius:16px;padding:24px;text-align:center;margin-bottom:24px'>
        <h1 style='color:#F5F0E8;margin:0;font-size:1.6rem'>🐦 {title}</h1>
        <p style='color:rgba(245,240,232,0.8);margin:4px 0 0;font-size:0.85rem'>Erstellt: {datetime.now().strftime('%d.%m.%Y %H:%M')}</p>
      </div>
      <div style='display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-bottom:24px'>
        <div style='background:white;border-radius:12px;padding:16px;text-align:center;box-shadow:0 2px 8px rgba(0,0,0,0.06)'>
          <div style='font-size:2rem;font-weight:700;color:#3D5A45'>{total}</div>
          <div style='font-size:0.8rem;color:#888'>Beobachtungen</div>
        </div>
        <div style='background:white;border-radius:12px;padding:16px;text-align:center;box-shadow:0 2px 8px rgba(0,0,0,0.06)'>
          <div style='font-size:2rem;font-weight:700;color:#3D5A45'>{arten}</div>
          <div style='font-size:0.8rem;color:#888'>Vogelarten</div>
        </div>
        <div style='background:white;border-radius:12px;padding:16px;text-align:center;box-shadow:0 2px 8px rgba(0,0,0,0.06)'>
          <div style='font-size:1.2rem;font-weight:700;color:#C17F3E'>{top_art}</div>
          <div style='font-size:0.8rem;color:#888'>Häufigste Art</div>
        </div>
        <div style='background:white;border-radius:12px;padding:16px;text-align:center;box-shadow:0 2px 8px rgba(0,0,0,0.06)'>
          <div style='font-size:1.2rem;font-weight:700;color:#C17F3E'>{top_ort}</div>
          <div style='font-size:0.8rem;color:#888'>Häufigster Ort</div>
        </div>
      </div>
      <table style='width:100%;border-collapse:collapse;background:white;border-radius:12px;overflow:hidden;box-shadow:0 2px 8px rgba(0,0,0,0.06)'>
        <thead>
          <tr style='background:#3D5A45;color:white'>
            <th style='padding:10px;text-align:left;font-size:0.85rem'>Datum</th>
            <th style='padding:10px;text-align:left;font-size:0.85rem'>Vogelart</th>
            <th style='padding:10px;text-align:left;font-size:0.85rem'>Ort</th>
            <th style='padding:10px;text-align:left;font-size:0.85rem'>Notizen</th>
          </tr>
        </thead>
        <tbody>{rows}</tbody>
      </table>
    </body></html>"""

# ── Main app ──────────────────────────────────────────────────────────────────
def main():
    df = load_data()

    # Header
    st.markdown("""
    <div class='app-header'>
      <h1>🐦 Vogelbeobachtungen</h1>
      <p>Ferienhaus Tagebuch</p>
    </div>
    """, unsafe_allow_html=True)

    # Tabs
    tab1, tab2, tab3, tab4 = st.tabs(["➕ Eintragen", "📋 Liste", "📊 Statistik", "📧 Berichte"])

    # ── TAB 1: Eintragen ──────────────────────────────────────────────────────
    with tab1:
        st.markdown("<div class='card'>", unsafe_allow_html=True)
        st.markdown("<div class='card-title'>🐦 Neue Beobachtung</div>", unsafe_allow_html=True)

        # Vogelart
        vogel_options = get_unique(df, "vogelart")
        new_vogel     = st.text_input("Vogelart eingeben", placeholder="z.B. Amsel, Rotkehlchen …")
        if vogel_options:
            selected_vogel = st.selectbox("… oder bekannte Art wählen", ["– neu eingeben –"] + vogel_options)
            vogelart = new_vogel.strip() if new_vogel.strip() else (
                "" if selected_vogel == "– neu eingeben –" else selected_vogel
            )
        else:
            vogelart = new_vogel.strip()

        st.markdown("---")

        # Ort
        ort_options = get_unique(df, "ort")
        new_ort     = st.text_input("Ort eingeben", placeholder="z.B. Terrasse, Küche, Garten-Nord …")
        if ort_options:
            selected_ort = st.selectbox("… oder bekannten Ort wählen", ["– neu eingeben –"] + ort_options)
            ort = new_ort.strip() if new_ort.strip() else (
                "" if selected_ort == "– neu eingeben –" else selected_ort
            )
        else:
            ort = new_ort.strip()

        st.markdown("---")

        # Datum
        beob_datum = st.date_input("Datum", value=date.today())

        # Notizen
        notizen = st.text_area("Notizen (optional)", placeholder="Besondere Merkmale, Verhalten …", height=80)

        st.markdown("</div>", unsafe_allow_html=True)

        if st.button("✅ Beobachtung speichern", type="primary"):
            if not vogelart:
                st.error("⚠️ Bitte eine Vogelart angeben!")
            elif not ort:
                st.error("⚠️ Bitte einen Ort angeben!")
            else:
                new_row = pd.DataFrame([{
                    "datum":        beob_datum.strftime("%Y-%m-%d"),
                    "vogelart":     vogelart,
                    "ort":          ort,
                    "notizen":      notizen,
                    "eingegeben_am": datetime.now().strftime("%Y-%m-%d %H:%M"),
                }])
                df = pd.concat([df, new_row], ignore_index=True)
                save_data(df)
                st.success(f"🐦 **{vogelart}** am {beob_datum.strftime('%d.%m.%Y')} bei **{ort}** gespeichert!")
                st.balloons()

    # ── TAB 2: Liste ─────────────────────────────────────────────────────────
    with tab2:
        if df.empty:
            st.info("Noch keine Beobachtungen eingetragen.")
        else:
            # Filter
            st.markdown("<div class='card'>", unsafe_allow_html=True)
            st.markdown("<div class='card-title'>🔍 Filtern</div>", unsafe_allow_html=True)
            f_art = st.selectbox("Vogelart", ["Alle"] + get_unique(df, "vogelart"), key="f_art")
            f_ort = st.selectbox("Ort",      ["Alle"] + get_unique(df, "ort"),      key="f_ort")
            st.markdown("</div>", unsafe_allow_html=True)

            fdf = df.copy()
            if f_art != "Alle": fdf = fdf[fdf["vogelart"] == f_art]
            if f_ort != "Alle": fdf = fdf[fdf["ort"]      == f_ort]

            fdf_sorted = fdf.sort_values("datum", ascending=False)

            st.markdown(f"<div style='margin-bottom:0.8rem'><span class='stat-badge'>{len(fdf_sorted)} Einträge</span></div>", unsafe_allow_html=True)

            for _, row in fdf_sorted.iterrows():
                d = datetime.strptime(row["datum"], "%Y-%m-%d").strftime("%d.%m.%Y") if row["datum"] else "–"
                note_str = f" · {row['notizen']}" if row.get("notizen") else ""
                st.markdown(f"""
                <div class='obs-item'>
                  <div class='obs-icon'>🐦</div>
                  <div>
                    <div class='obs-name'>{row['vogelart']}</div>
                    <div class='obs-meta'>📅 {d} &nbsp;·&nbsp; 📍 {row['ort']}{note_str}</div>
                  </div>
                </div>""", unsafe_allow_html=True)

            # CSV Download
            csv_bytes = fdf_sorted.to_csv(index=False).encode("utf-8-sig")
            st.download_button("⬇️ Als CSV herunterladen", csv_bytes, "vogelbeobachtungen.csv", "text/csv")

    # ── TAB 3: Statistik ──────────────────────────────────────────────────────
    with tab3:
        if df.empty:
            st.info("Noch keine Daten für Statistiken.")
        else:
            total = len(df)
            arten = df["vogelart"].nunique()
            orte  = df["ort"].nunique()

            c1, c2, c3 = st.columns(3)
            c1.metric("Beobachtungen", total)
            c2.metric("Vogelarten",    arten)
            c3.metric("Orte",          orte)

            # Top Vogelarten
            top_art = df["vogelart"].value_counts().reset_index()
            top_art.columns = ["Vogelart", "Anzahl"]
            fig1 = px.bar(top_art.head(10), x="Anzahl", y="Vogelart", orientation="h",
                          color_discrete_sequence=["#6B8F71"],
                          title="🐦 Häufigste Vogelarten")
            fig1.update_layout(
                paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                margin=dict(l=0, r=0, t=40, b=0), yaxis=dict(autorange="reversed"),
                font=dict(family="Lato"))
            st.plotly_chart(fig1, use_container_width=True)

            # Beobachtungen pro Monat
            df["datum_dt"] = pd.to_datetime(df["datum"], errors="coerce")
            df["monat"]    = df["datum_dt"].dt.to_period("M").astype(str)
            monthly = df.groupby("monat").size().reset_index(name="Anzahl")
            fig2 = px.line(monthly, x="monat", y="Anzahl",
                           markers=True, color_discrete_sequence=["#3D5A45"],
                           title="📅 Beobachtungen pro Monat")
            fig2.update_layout(
                paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                margin=dict(l=0, r=0, t=40, b=0), xaxis_title="", yaxis_title="Anzahl",
                font=dict(family="Lato"))
            st.plotly_chart(fig2, use_container_width=True)

            # Top Orte
            top_ort = df["ort"].value_counts().reset_index()
            top_ort.columns = ["Ort", "Anzahl"]
            fig3 = px.pie(top_ort.head(8), names="Ort", values="Anzahl",
                          color_discrete_sequence=px.colors.sequential.Greens_r,
                          title="📍 Beobachtungen nach Ort")
            fig3.update_layout(paper_bgcolor="rgba(0,0,0,0)", font=dict(family="Lato"))
            st.plotly_chart(fig3, use_container_width=True)

    # ── TAB 4: Berichte ───────────────────────────────────────────────────────
    with tab4:
        st.markdown("<div class='card'>", unsafe_allow_html=True)
        st.markdown("<div class='card-title'>🗂️ Bericht erstellen</div>", unsafe_allow_html=True)

        if not df.empty:
            r_arten = st.multiselect("Vogelarten filtern (leer = alle)",
                                     get_unique(df, "vogelart"), key="r_arten")
            r_orte  = st.multiselect("Orte filtern (leer = alle)",
                                     get_unique(df, "ort"), key="r_orte")

            col_a, col_b = st.columns(2)
            with col_a:
                r_von = st.date_input("Von Datum", value=date(date.today().year, 1, 1), key="r_von")
            with col_b:
                r_bis = st.date_input("Bis Datum", value=date.today(), key="r_bis")

            r_titel = st.text_input("Berichtstitel", value="Vogelbeobachtungs-Bericht")

            # Build filtered df
            rdf = df.copy()
            rdf["datum_dt"] = pd.to_datetime(rdf["datum"], errors="coerce")
            rdf = rdf[(rdf["datum_dt"] >= pd.Timestamp(r_von)) & (rdf["datum_dt"] <= pd.Timestamp(r_bis))]
            if r_arten: rdf = rdf[rdf["vogelart"].isin(r_arten)]
            if r_orte:  rdf = rdf[rdf["ort"].isin(r_orte)]

            st.markdown(f"<div style='margin:0.5rem 0'><span class='stat-badge'>{len(rdf)} Einträge gefunden</span></div>", unsafe_allow_html=True)
            st.markdown("</div>", unsafe_allow_html=True)

            html_report = build_report_html(rdf, r_titel)

            # Download HTML
            st.download_button(
                "⬇️ Bericht als HTML herunterladen",
                html_report.encode("utf-8"),
                f"vogelbericht_{date.today().strftime('%Y%m%d')}.html",
                "text/html"
            )

            # Download CSV
            csv_rep = rdf[["datum","vogelart","ort","notizen"]].to_csv(index=False).encode("utf-8-sig")
            st.download_button("⬇️ Bericht als CSV herunterladen", csv_rep,
                               f"vogelbericht_{date.today().strftime('%Y%m%d')}.csv", "text/csv")

            st.markdown("---")

            # Send via Gmail
            st.markdown("<div class='card'>", unsafe_allow_html=True)
            st.markdown("<div class='card-title'>📧 Per E-Mail senden</div>", unsafe_allow_html=True)
            if st.button("📨 Bericht jetzt per E-Mail senden", type="primary"):
                ok, msg = send_gmail(
                    subject=f"🐦 {r_titel} – {date.today().strftime('%d.%m.%Y')}",
                    body_html=html_report,
                    attachment_bytes=csv_rep,
                    attachment_name=f"vogelbericht_{date.today().strftime('%Y%m%d')}.csv"
                )
                if ok:
                    st.success(msg)
                else:
                    st.error(msg)
            st.markdown("</div>", unsafe_allow_html=True)

        else:
            st.info("Noch keine Daten vorhanden.")
            st.markdown("</div>", unsafe_allow_html=True)

        # Monthly auto-email info
        st.markdown("""
        <div style='background:rgba(107,143,113,0.08);border-radius:12px;padding:1rem;margin-top:1rem;font-size:0.82rem;color:#555'>
          💡 <strong>Monatlicher Auto-Bericht:</strong> Für automatische monatliche E-Mails kannst du einen 
          kostenlosen Cron-Job bei <a href='https://cron-job.org' target='_blank'>cron-job.org</a> einrichten, 
          der <code>/?auto_report=1</code> aufruft.
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<div class='bottom-spacer'></div>", unsafe_allow_html=True)


# ── Entry point ───────────────────────────────────────────────────────────────
if check_password():
    main()
