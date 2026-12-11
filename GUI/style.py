"""
Feuille de style CSS commune pour l'interface Streamlit PMP SimPro
(thème sombre industriel glassmorphique #0A101D / #0E1726, accent orange #F97316).
"""

import streamlit as st

COULEUR_FOND = "#0B111E"
COULEUR_PANNEAU = "#131C2B"
COULEUR_ACCENT = "#F97316"
COULEUR_ACCENT_HOVER = "#EA580C"
COULEUR_TEXTE = "#F1F5F9"
COULEUR_TEXTE_SECONDAIRE = "#94A3B8"


def appliquer_style_commun() -> None:
    """Injecte le CSS global PMP SimPro dans la page Streamlit courante."""
    st.markdown(
        """
        <style>
        /* Fond global industriel sombre */
        .stApp {
            background:
                radial-gradient(circle at 18% 12%, rgba(30, 64, 110, 0.28) 0%, transparent 45%),
                radial-gradient(circle at 85% 88%, rgba(249, 115, 22, 0.10) 0%, transparent 42%),
                linear-gradient(180deg, #0A101D 0%, #0E1726 55%, #0A101D 100%);
            color: #F1F5F9;
        }
        [data-testid="stHeader"] {
            background: transparent;
        }
        .block-container {
            padding-top: 1.1rem !important;
            padding-bottom: 2rem !important;
            max-width: 1440px;
        }
        h1, h2, h3, h4 {
            color: #F8FAFC;
        }

        /* Barre latérale */
        section[data-testid="stSidebar"] {
            background: rgba(15, 23, 38, 0.92);
            border-right: 1px solid rgba(148, 163, 184, 0.14);
        }
        section[data-testid="stSidebar"] .stMarkdown h2,
        section[data-testid="stSidebar"] .stMarkdown h3 {
            color: #F8FAFC;
            letter-spacing: 0.01em;
        }

        /* Navbar supérieure PMP SimPro */
        .pmp-navbar {
            display: flex;
            flex-wrap: wrap;
            align-items: center;
            justify-content: space-between;
            gap: 12px;
            padding: 12px 18px;
            margin-bottom: 14px;
            background: rgba(17, 25, 39, 0.85);
            backdrop-filter: blur(12px);
            border: 1px solid rgba(148, 163, 184, 0.18);
            border-radius: 14px;
            box-shadow: 0 8px 28px rgba(0, 0, 0, 0.35);
        }
        .pmp-brand {
            display: flex;
            align-items: center;
            gap: 11px;
        }
        .pmp-logo {
            width: 34px;
            height: 34px;
            border-radius: 9px;
            background: linear-gradient(135deg, #F97316, #C2410C);
            display: flex;
            align-items: center;
            justify-content: center;
            font-weight: 800;
            color: #FFFFFF;
            font-size: 16px;
            box-shadow: 0 4px 14px rgba(249, 115, 22, 0.35);
        }
        .pmp-brand-title {
            font-size: 16px;
            font-weight: 700;
            color: #F8FAFC;
            line-height: 1.1;
        }
        .pmp-brand-sub {
            font-size: 11.5px;
            color: #94A3B8;
        }
        .pmp-status-pill {
            display: inline-flex;
            align-items: center;
            gap: 7px;
            padding: 5px 12px;
            border-radius: 999px;
            background: rgba(16, 185, 129, 0.14);
            border: 1px solid rgba(16, 185, 129, 0.35);
            color: #34D399;
            font-size: 12px;
            font-weight: 600;
        }
        .pmp-dot {
            width: 7px;
            height: 7px;
            border-radius: 50%;
            background: #10B981;
            box-shadow: 0 0 8px #10B981;
        }

        /* Boutons de navigation et CTA */
        div[data-testid="stHorizontalBlock"] .stButton > button {
            border-radius: 9px !important;
            font-size: 12.5px !important;
            font-weight: 600 !important;
            padding: 0.44rem 0.68rem !important;
            transition: all 0.16s ease !important;
        }
        div[data-testid="stHorizontalBlock"] .stButton > button[kind="secondary"] {
            background: rgba(23, 33, 51, 0.75) !important;
            border: 1px solid rgba(148, 163, 184, 0.18) !important;
            color: #CBD5E1 !important;
        }
        div[data-testid="stHorizontalBlock"] .stButton > button[kind="secondary"]:hover {
            border-color: rgba(249, 115, 22, 0.55) !important;
            color: #FFFFFF !important;
        }
        div[data-testid="stHorizontalBlock"] .stButton > button[kind="primary"] {
            background: linear-gradient(135deg, #F97316, #EA580C) !important;
            border: 1px solid #FB923C !important;
            color: #FFFFFF !important;
            box-shadow: 0 4px 16px rgba(249, 115, 22, 0.32) !important;
        }

        /* Cartes métriques Streamlit (si utilisées) */
        div[data-testid="stMetric"] {
            background: rgba(20, 29, 45, 0.84);
            border: 1px solid rgba(148, 163, 184, 0.16);
            border-radius: 12px;
            padding: 0.9rem 1.1rem;
            box-shadow: 0 4px 18px rgba(0, 0, 0, 0.25);
        }
        div[data-testid="stMetric"] label {
            color: #94A3B8 !important;
        }
        div[data-testid="stMetric"] div[data-testid="stMetricValue"] {
            color: #F8FAFC !important;
        }

        /* Cartes KPI HTML */
        .pmp-kpi-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(195px, 1fr));
            gap: 12px;
            margin: 12px 0 18px 0;
        }
        .pmp-kpi-card {
            background: rgba(20, 29, 45, 0.84);
            backdrop-filter: blur(10px);
            border: 1px solid rgba(148, 163, 184, 0.16);
            border-radius: 12px;
            padding: 14px 16px;
            box-shadow: 0 4px 18px rgba(0, 0, 0, 0.25);
        }
        .pmp-kpi-label {
            font-size: 12px;
            color: #94A3B8;
            font-weight: 500;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }
        .pmp-kpi-value {
            font-size: 24px;
            font-weight: 700;
            color: #F8FAFC;
            margin: 6px 0 6px 0;
            font-variant-numeric: tabular-nums;
        }
        .pmp-kpi-badge {
            display: inline-block;
            font-size: 11px;
            font-weight: 600;
            padding: 2px 8px;
            border-radius: 999px;
            background: rgba(16, 185, 129, 0.14);
            border: 1px solid rgba(16, 185, 129, 0.28);
            color: #34D399;
        }
        .pmp-kpi-badge-amber {
            background: rgba(249, 115, 22, 0.14);
            border-color: rgba(249, 115, 22, 0.32);
            color: #FB923C;
        }

        /* Hero Accueil et En-têtes de pages */
        .pmp-hero {
            background: linear-gradient(145deg, rgba(22, 32, 49, 0.88), rgba(14, 21, 34, 0.92));
            border: 1px solid rgba(148, 163, 184, 0.20);
            border-radius: 16px;
            padding: 34px 28px 26px 28px;
            text-align: center;
            box-shadow: 0 18px 45px rgba(0, 0, 0, 0.42);
            margin-bottom: 18px;
        }
        .pmp-hero h1 {
            font-size: 32px;
            font-weight: 800;
            letter-spacing: 0.02em;
            color: #FFFFFF;
            margin-bottom: 8px;
        }
        .pmp-hero-sub {
            font-size: 15.5px;
            color: #CBD5E1;
            font-weight: 500;
            margin-bottom: 8px;
        }
        .pmp-hero-desc {
            font-size: 13px;
            color: #94A3B8;
            max-width: 680px;
            margin: 0 auto 8px auto;
            line-height: 1.5;
        }
        .pmp-page-banner {
            background: linear-gradient(145deg, rgba(22, 32, 49, 0.88), rgba(14, 21, 34, 0.92));
            border: 1px solid rgba(148, 163, 184, 0.20);
            border-radius: 14px;
            padding: 18px 22px;
            margin-bottom: 16px;
            box-shadow: 0 10px 30px rgba(0, 0, 0, 0.30);
        }
        .pmp-page-banner h2 {
            font-size: 22px;
            font-weight: 800;
            color: #F8FAFC;
            margin: 0 0 4px 0;
        }
        .pmp-page-banner p {
            font-size: 13px;
            color: #94A3B8;
            margin: 0;
        }

        /* Cartes génériques & modules */
        .pmp-card {
            background: rgba(19, 28, 43, 0.86);
            border: 1px solid rgba(148, 163, 184, 0.16);
            border-radius: 13px;
            padding: 16px 18px;
            margin-bottom: 14px;
            box-shadow: 0 6px 22px rgba(0, 0, 0, 0.24);
        }
        .pmp-card-title {
            font-size: 15px;
            font-weight: 700;
            color: #F8FAFC;
            margin-bottom: 8px;
        }
        .pmp-module-card {
            background: rgba(19, 28, 43, 0.86);
            border: 1px solid rgba(148, 163, 184, 0.16);
            border-radius: 12px;
            padding: 16px 18px;
            min-height: 112px;
            margin-bottom: 8px;
        }
        .pmp-module-title {
            font-size: 14px;
            font-weight: 700;
            color: #F8FAFC;
            margin-bottom: 6px;
        }
        .pmp-module-desc {
            font-size: 12.5px;
            color: #94A3B8;
            line-height: 1.45;
        }
        .pmp-info-box {
            background: rgba(30, 58, 95, 0.28);
            border: 1px solid rgba(56, 189, 248, 0.30);
            border-radius: 10px;
            padding: 12px 16px;
            color: #BAE6FD;
            font-size: 12.5px;
            line-height: 1.5;
            margin-top: 12px;
            margin-bottom: 12px;
        }

        /* Tableau de validation personnalisé */
        .pmp-table-wrap {
            overflow-x: auto;
            border-radius: 12px;
            border: 1px solid rgba(148, 163, 184, 0.16);
            background: rgba(17, 25, 39, 0.88);
            margin-bottom: 14px;
        }
        table.pmp-val-table {
            width: 100%;
            border-collapse: collapse;
            font-size: 12.5px;
        }
        table.pmp-val-table th {
            text-align: left;
            padding: 10px 12px;
            color: #94A3B8;
            font-weight: 600;
            border-bottom: 1px solid rgba(148, 163, 184, 0.18);
            background: rgba(15, 23, 38, 0.9);
        }
        table.pmp-val-table td {
            padding: 9px 12px;
            color: #E2E8F0;
            border-bottom: 1px solid rgba(148, 163, 184, 0.10);
        }
        table.pmp-val-table tr:hover td {
            background: rgba(30, 41, 59, 0.55);
        }
        .pill-ok {
            display: inline-block;
            padding: 2px 9px;
            border-radius: 999px;
            font-size: 11px;
            font-weight: 700;
            background: rgba(16, 185, 129, 0.16);
            border: 1px solid rgba(16, 185, 129, 0.40);
            color: #34D399;
        }
        .pill-warn {
            display: inline-block;
            padding: 2px 9px;
            border-radius: 999px;
            font-size: 11px;
            font-weight: 700;
            background: rgba(245, 158, 11, 0.16);
            border: 1px solid rgba(245, 158, 11, 0.40);
            color: #FBBF24;
        }
        .pmp-footer {
            text-align: center;
            font-size: 11.5px;
            color: #64748B;
            margin-top: 22px;
            padding-top: 12px;
            border-top: 1px solid rgba(148, 163, 184, 0.12);
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
