"""
Feuille de style CSS commune pour l'application Streamlit multipage
(thème sombre bleu nuit #0B2540, panneaux #0E2F4F, accent vert #A8D13D).
"""

import streamlit as st

COULEUR_FOND = "#0B2540"
COULEUR_PANNEAU = "#0E2F4F"
COULEUR_ACCENT = "#A8D13D"
COULEUR_ACCENT_HOVER = "#BBE054"
COULEUR_TEXTE = "#F1F5F9"
COULEUR_TEXTE_SECONDAIRE = "#CBD5E1"


def appliquer_style_commun() -> None:
    """Injecte le CSS commun du thème sombre dans la page Streamlit courante."""
    st.markdown(
        f"""
        <style>
        /* Fond global et barre latérale */
        .stApp {{
            background-color: {COULEUR_FOND};
            color: {COULEUR_TEXTE};
        }}
        section[data-testid="stSidebar"] {{
            background-color: {COULEUR_PANNEAU};
            border-right: 1px solid rgba(168, 209, 61, 0.25);
        }}
        section[data-testid="stSidebar"] * {{
            color: {COULEUR_TEXTE};
        }}

        /* Titres et texte */
        h1, h2, h3, h4 {{
            color: #FFFFFF;
        }}

        /* Cartes métriques */
        div[data-testid="stMetric"] {{
            background-color: {COULEUR_PANNEAU};
            border: 1px solid rgba(168, 209, 61, 0.28);
            border-radius: 10px;
            padding: 0.9rem 1.1rem;
        }}
        div[data-testid="stMetric"] label {{
            color: {COULEUR_TEXTE_SECONDAIRE} !important;
        }}
        div[data-testid="stMetric"] div[data-testid="stMetricValue"] {{
            color: #FFFFFF !important;
        }}

        /* Panneau d'information générique */
        .panneau-sombre {{
            background-color: {COULEUR_PANNEAU};
            border: 1px solid rgba(255, 255, 255, 0.14);
            border-radius: 10px;
            padding: 1.15rem 1.3rem;
            margin-bottom: 1rem;
        }}

        /* Page d'accueil : bloc gauche */
        .accueil-eyebrow {{
            color: {COULEUR_ACCENT};
            font-size: 0.78rem;
            font-weight: 700;
            letter-spacing: 0.14em;
            text-transform: uppercase;
            margin-bottom: 0.45rem;
        }}
        .accueil-titre {{
            color: #FFFFFF;
            font-size: 2.55rem;
            font-weight: 800;
            line-height: 1.12;
            margin: 0 0 0.85rem 0;
        }}
        .accueil-filet {{
            width: 48px;
            height: 3px;
            background-color: {COULEUR_ACCENT};
            border-radius: 2px;
            margin-bottom: 0.9rem;
        }}
        .accueil-label {{
            color: {COULEUR_TEXTE_SECONDAIRE};
            font-size: 0.74rem;
            font-weight: 700;
            letter-spacing: 0.14em;
            text-transform: uppercase;
            margin-bottom: 0.45rem;
        }}
        .accueil-resume {{
            color: #E2E8F0;
            font-size: 0.96rem;
            line-height: 1.62;
            margin: 0;
        }}

        /* Page d'accueil : bandeau bas */
        .st-key-bandeau_accueil {{
            background-color: {COULEUR_PANNEAU};
            border-top: 2px solid {COULEUR_ACCENT};
            border-radius: 0 0 10px 10px;
            padding: 1.35rem 1.5rem 1.5rem 1.5rem;
            margin-top: 1.1rem;
        }}
        .bandeau-label {{
            color: {COULEUR_TEXTE_SECONDAIRE};
            font-size: 0.75rem;
            font-weight: 700;
            letter-spacing: 0.12em;
            text-transform: uppercase;
            margin-bottom: 0.85rem;
        }}

        /* Gros boutons verts Flowsheet A / B sur l'accueil */
        .st-key-btn_accueil_flowsheet_a button,
        .st-key-btn_accueil_flowsheet_b button {{
            background-color: {COULEUR_ACCENT};
            color: {COULEUR_FOND};
            border: none;
            border-radius: 10px;
            padding: 0.95rem 1.25rem;
            min-height: 4.5rem;
            font-weight: 700;
            text-align: left;
            justify-content: flex-start;
            transition: background-color 0.15s ease, transform 0.1s ease;
        }}
        .st-key-btn_accueil_flowsheet_a button:hover,
        .st-key-btn_accueil_flowsheet_b button:hover {{
            background-color: {COULEUR_ACCENT_HOVER};
            color: {COULEUR_FOND};
        }}
        .st-key-btn_accueil_flowsheet_a button p,
        .st-key-btn_accueil_flowsheet_b button p {{
            color: {COULEUR_FOND};
            font-size: 0.96rem;
            line-height: 1.35;
            margin: 0;
        }}

        /* Rangée des 6 boutons à contour blanc sur l'accueil + bouton Abstract */
        .st-key-btn_accueil_abstract button,
        .st-key-btn_accueil_tdb button,
        .st-key-btn_accueil_params button,
        .st-key-btn_accueil_val button,
        .st-key-btn_accueil_conv button,
        .st-key-btn_accueil_sens button,
        .st-key-btn_accueil_export button {{
            background-color: transparent;
            color: #FFFFFF;
            border: 1px solid rgba(255, 255, 255, 0.55);
            border-radius: 8px;
            padding: 0.55rem 0.75rem;
            font-weight: 600;
            font-size: 0.88rem;
            transition: border-color 0.15s ease, background-color 0.15s ease;
        }}
        .st-key-btn_accueil_abstract button {{
            border-color: {COULEUR_ACCENT};
            color: {COULEUR_ACCENT};
            margin-top: 0.85rem;
            padding: 0.55rem 1.2rem;
        }}
        .st-key-btn_accueil_abstract button:hover,
        .st-key-btn_accueil_tdb button:hover,
        .st-key-btn_accueil_params button:hover,
        .st-key-btn_accueil_val button:hover,
        .st-key-btn_accueil_conv button:hover,
        .st-key-btn_accueil_sens button:hover,
        .st-key-btn_accueil_export button:hover {{
            border-color: {COULEUR_ACCENT};
            background-color: rgba(168, 209, 61, 0.14);
            color: #FFFFFF;
        }}

        /* Bouton principal vert (ex. Lancer la simulation) */
        .st-key-btn_lancer_sim button,
        .st-key-btn_appliquer_params button {{
            background-color: {COULEUR_ACCENT};
            color: {COULEUR_FOND};
            border: none;
            border-radius: 8px;
            font-weight: 700;
            padding: 0.65rem 1.4rem;
        }}
        .st-key-btn_lancer_sim button:hover,
        .st-key-btn_appliquer_params button:hover {{
            background-color: {COULEUR_ACCENT_HOVER};
            color: {COULEUR_FOND};
        }}
        .st-key-btn_lancer_sim button p,
        .st-key-btn_appliquer_params button p {{
            color: {COULEUR_FOND};
            font-weight: 700;
        }}

        /* Cartes de navigation du Tableau de bord */
        .tdb-carte {{
            background-color: {COULEUR_PANNEAU};
            border: 1px solid rgba(168, 209, 61, 0.25);
            border-radius: 10px 10px 0 0;
            padding: 0.95rem 1.05rem 0.7rem 1.05rem;
        }}
        .tdb-carte-titre {{
            color: {COULEUR_ACCENT};
            font-size: 1.02rem;
            font-weight: 700;
            margin-bottom: 0.3rem;
        }}
        .tdb-carte-desc {{
            color: {COULEUR_TEXTE_SECONDAIRE};
            font-size: 0.85rem;
            min-height: 2.4rem;
            margin: 0;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )
