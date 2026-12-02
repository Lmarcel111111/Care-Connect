import streamlit as st
import pandas as pd
import re

# ==============================================================================
# SEITENKONFIGURATION
# ==============================================================================
st.set_page_config(
    page_title="CareConnect – Moderne Alltagshilfe",
    page_icon="🤝",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==============================================================================
# MODERNES HEALTH-TECH DESIGN (Creme, Salbeigrün & Terrakotta via Custom CSS)
# ==============================================================================
st.markdown("""
    <style>
    /* Gesamter Hintergrund in warmem Creme-Ton */
    .stApp {
        background-color: #F7F5F0;
        color: #1E352F;
    }
    
    /* Seitenleiste */
    [data-testid="stSidebar"] {
        background-color: #EFECE6;
        border-right: 1px solid #DFDBD2;
    }
    
    /* Überschriften in tiefem Tannen-/Salbeigrün */
    h1, h2, h3, h4 {
        color: #1E352F !important;
        font-family: 'Helvetica Neue', sans-serif;
    }
    
    /* Standard-Buttons (Terrakotta-Akzent für wichtige Aktionen) */
    .stButton>button {
        background-color: #C87D65;
        color: white;
        border: none;
        border-radius: 12px;
        padding: 0.6rem 1.2rem;
        font-weight: 600;
        width: 100%;
        transition: all 0.2s ease;
    }
    .stButton>button:hover {
        background-color: #B36A53;
        color: white;
        box-shadow: 0 4px 12px rgba(200, 125, 101, 0.3);
    }

    /* Weiße, abgerundete Karten für Inhalte */
    .ui-card {
        background-color: #FFFFFF;
        padding: 20px;
        border-radius: 16px;
        box-shadow: 0 4px 15px rgba(30, 53, 47, 0.05);
        margin-bottom: 16px;
        border: 1px solid #EAE6DF;
    }

    /* Grüne Premium-Upgrade-Karte in der Seitenleiste */
    .premium-card {
        background: linear-gradient(135deg, #2D4F43 0%, #1E352F 100%);
        color: #FFFFFF;
        padding: 18px;
        border-radius: 16px;
        margin: 12px 0;
        box-shadow: 0 6px 16px rgba(30, 53, 47, 0.15);
    }
    .premium-card h4 {
        color: #FFFFFF !important;
        margin-top: 0;
    }

    /* Dezente Werbekarte im Basis-Tarif */
    .ad-card {
        background-color: #FFFFFF;
        border: 1px dashed #C87D65;
        padding: 14px;
        border-radius: 14px;
        font-size: 13px;
        color: #4A5D58;
        margin-top: 12px;
    }

    /* Helfer-Profilkarte mit Match-Badge */
    .helper-card {
        background-color: #FFFFFF;
        border-radius: 14px;
        padding: 14px 18px;
        margin-bottom: 12px;
        border: 1px solid #E5E0D8;
        display: flex;
        justify-content: space-between;
        align-items: center;
    }
    .match-circle {
        background-color: #E8F1EE;
        color: #1E352F;
        border: 2px solid #2D4F43;
        border-radius: 50%;
        width: 54px;
        height: 54px;
        display: flex;
        align-items: center;
        justify-content: center;
        font-weight: bold;
        font-size: 15px;
    }
    .badge-pill {
        background-color: #E5E0D8;
        color: #1E352F;
        padding: 4px 10px;
        border-radius: 20px;
        font-size: 12px;
        font-weight: 600;
        vertical-align: middle;
    }
    .badge-premium {
        background-color: #D4AF37;
        color: #1E352F;
    }
    </style>
    """, unsafe_allow_html=True)

# ==============================================================================
# SESSION STATE & DATEN
# ==============================================================================
if "rolle" not in st.session_state:
    st.session_state.rolle = "Hilfesuchende"
if "abo_hilfesuchende" not in st.session_state:
    st.session_state.abo_hilfesuchende = False
if "abo_helfer" not in st.session_state:
    st.session_state.abo_helfer = False

if "auftraege" not in st.session_state:
    st.session_state.auftraege = [
        {
            "id": 101,
            "titel": "Wocheneinkauf im Supermarkt erledigen",
            "kategorie": "Einkaufen",
            "ort": "München-Schwabing",
            "distanz_km": 1.2,
            "zeitpunkt": "Morgen, 10:00 Uhr",
            "verguetung": 20.00,
            "status": "Offen",
            "ersteller": "Helga M. (78)"
        },
        {
            "id": 102,
            "titel": "30 Min. Gassigehen mit Golden Retriever",
            "kategorie": "Haustier",
            "ort": "München-Maxvorstadt",
            "distanz_km": 2.5,
            "zeitpunkt": "Heute, 16:30 Uhr",
            "verguetung": 15.00,
            "status": "Offen",
            "ersteller": "Werner K. (82)"
        }
    ]

HELFER_DATENBANK = [
    {"name": "Lukas (22)", "info": "BWL-Student · Verifiziert", "avatar": "👨🏼‍🎓", "skills": ["Einkaufen", "Haushalt", "Technik"], "distanz_km": 0.8, "bewertung": 4.9, "premium": True},
    {"name": "Elena (23)", "info": "Medizin-Studentin · Verifiziert", "avatar": "👩🏻‍⚕️", "skills": ["Begleitung", "Einkaufen", "Haushalt"], "distanz_km": 1.1, "bewertung": 5.0, "premium": True},
    {"name": "Sarah (24)", "info": "Lehramt · Verifiziert", "avatar": "👩🏽‍🏫", "skills": ["Haustier", "Einkaufen", "Begleitung"], "distanz_km": 1.5, "bewertung": 4.8, "premium": False},
    {"name": "Jonas (21)", "info": "Informatik · Verifiziert", "avatar": "👨🏻‍💻", "skills": ["Technik", "Haushalt"], "distanz_km": 3.2, "bewertung": 4.7, "premium": False},
]

# ==============================================================================
# LOGIK-FUNKTIONEN
# ==============================================================================
def berechne_provision(betrag: float, satz: float = 0.15) -> tuple[float, float]:
    provision = round(betrag * satz, 2)
    auszahlung = round(betrag - provision, 2)
    return provision, auszahlung

def ki_sprachparser(gesprochener_text: str) -> dict:
    text_lower = gesprochener_text.lower()
    if any(w in text_lower for w in ["einkauf", "supermarkt"]):
        kategorie = "Einkaufen"
    elif any(w in text_lower for w in ["hund", "gassi"]):
        kategorie = "Haustier"
    elif any(w in text_lower for w in ["putzen", "haushalt"]):
        kategorie = "Haushalt"
    else:
        kategorie = "Begleitung"
    preis_match = re.search(r"(\d+)\s*euro", text_lower)
    verguetung = float(preis_match.group(1)) if preis_match else 20.0
    return {"titel": gesprochener_text.capitalize(), "kategorie": kategorie, "verguetung": verguetung}

def berechne_matches(kategorie: str, max_distanz: float) -> list:
    matches = []
    for h in HELFER_DATENBANK:
        if h["distanz_km"] <= max_distanz:
            score = 50
            if kategorie in h["skills"]:
                score += 30
            score += max(0, int((5 - h["distanz_km"]) * 3))
            score += int((h["bewertung"] - 4.0) * 5)
            if h["premium"]:
                score = min(99, score + 5)
            helfer_copy = h.copy()
            helfer_copy["score"] = score
            matches.append(helfer_copy)
    return sorted(matches, key=lambda x: x["score"], reverse=True)

# ==============================================================================
# SEITENLEISTE: LOGO, TARIF-KARTE & WERBUNG
# ==============================================================================
with st.sidebar:
    st.markdown("## 🤝 CareConnect")
    st.caption("Alltagshilfe sicher & herzlich verbinden")
    st.divider()
    
    is_hilfesuchende = (st.session_state.rolle == "Hilfesuchende")
    aktuell_premium = st.session_state.abo_hilfesuchende if is_hilfesuchende else st.session_state.abo_helfer
    abo_name = "Family Plus (9,99 €)" if is_hilfesuchende else "Helper Pro (4,99 €)"

    st.markdown("### Mein Tarif-Modell")
    if not aktuell_premium:
        st.write("**Basis-Version (0,00 €)** · Werbefinanziert + 15 % Vermittlung")
        
        # Dunkelgrüne Premium-Karte wie im Entwurf
        vorteile = "✅ Familienverwaltung<br>✅ 100 % Werbefrei<br>✅ Direktkontakt zu Helfern" if is_hilfesuchende else "✅ Top-Platzierung im Matching<br>✅ 100 % Werbefrei<br>✅ Steuer- & CSV-Export"
        st.markdown(f"""
            <div class="premium-card">
                <h4>✨ Upgrade auf {abo_name}</h4>
                <p style="font-size:13px; line-height:1.6;">{vorteile}</p>
            </div>
        """, unsafe_allow_html=True)
        
        if st.button(f"Jetzt {abo_name} aktivieren"):
            if is_hilfesuchende:
                st.session_state.abo_hilfesuchende = True
            else:
                st.session_state.abo_helfer = True
            st.rerun()

        # Werbe-Karte nur im kostenlosen Basis-Tarif
        st.markdown("""
            <div class="ad-card">
                <b>Sanitätshaus Müller</b><br>
                <i>Anzeige (Basis-Tarif):</i> 10 % Rabatt auf Alltagshilfen & Gehstöcke in Ihrer Nähe.
            </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown(f"""
            <div class="premium-card">
                <h4>👑 {abo_name} aktiv</h4>
                <p style="font-size:13px;">Sie nutzen alle Premium-Vorteile komplett ohne Werbung.</p>
            </div>
        """, unsafe_allow_html=True)
        if st.button("Abo beenden (Zurück zu Basis)"):
            if is_hilfesuchende:
                st.session_state.abo_hilfesuchende = False
            else:
                st.session_state.abo_helfer = False
            st.rerun()

    st.divider()
    st.caption("Modul 2.5 Digital Business · Team 21_Slamka")

# ==============================================================================
# OBERE ROLLEN-UMSCHALTUNG (Zentriert wie im Design-Entwurf)
# ==============================================================================
_, nav_col1, nav_col2, _ = st.columns([1.5, 1, 1, 1.5])
with nav_col1:
