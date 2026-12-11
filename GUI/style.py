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
                radial-gradient(circle at 16% 10%, rgba(30, 64, 110, 0.30) 0%, transparent 45%),
                radial-gradient(circle at 86% 88%, rgba(249, 115, 22, 0.11) 0%, transparent 42%),
                linear-gradient(180deg, #0A101D 0%, #0E1726 55%, #0A101D 100%);
            color: #F1F5F9;
            font-family: "Inter", "Segoe UI", system-ui, -apple-system, sans-serif;
        }
        [data-testid="stHeader"] {
            background: transparent;
        }
        /* Masquer les ancres de liens Streamlit sur les titres */
        [data-testid="stHeaderActionElements"],
        .pmp-hero h1 a,
        .pmp-page-banner h2 a {
            display: none !important;
        }
        .block-container {
            padding-top: 1.05rem !important;
            padding-bottom: 2.2rem !important;
            max-width: 1440px;
        }
        h1, h2, h3, h4 {
            color: #F8FAFC;
            letter-spacing: -0.01em;
        }

        /* Barre latérale */
        section[data-testid="stSidebar"] {
            background: rgba(13, 20, 34, 0.95);
            border-right: 1px solid rgba(148, 163, 184, 0.14);
        }
        section[data-testid="stSidebar"] .stMarkdown h2,
        section[data-testid="stSidebar"] .stMarkdown h3 {
            color: #F8FAFC;
            font-size: 0.95rem;
            letter-spacing: 0.01em;
        }

        /* Navbar supérieure PMP SimPro */
        .pmp-navbar {
            display: flex;
            flex-wrap: wrap;
            align-items: center;
            justify-content: space-between;
            gap: 12px;
            padding: 13px 20px;
            margin-bottom: 12px;
            background: linear-gradient(135deg, rgba(17, 25, 39, 0.92), rgba(22, 33, 52, 0.86));
            backdrop-filter: blur(14px);
            border: 1px solid rgba(148, 163, 184, 0.20);
            border-top: 2px solid rgba(249, 115, 22, 0.70);
            border-radius: 14px;
            box-shadow: 0 10px 30px rgba(0, 0, 0, 0.38);
        }
        .pmp-brand {
            display: flex;
            align-items: center;
            gap: 12px;
        }
        .pmp-logo {
            width: 36px;
            height: 36px;
            border-radius: 10px;
            background: linear-gradient(135deg, #FB923C, #EA580C 55%, #C2410C);
            display: flex;
            align-items: center;
            justify-content: center;
            font-weight: 800;
            color: #FFFFFF;
            font-size: 17px;
            box-shadow: 0 4px 16px rgba(249, 115, 22, 0.40);
        }
        .pmp-brand-title {
            font-size: 16.5px;
            font-weight: 800;
            color: #F8FAFC;
            line-height: 1.15;
            letter-spacing: 0.01em;
        }
        .pmp-brand-sub {
            font-size: 11.5px;
            color: #94A3B8;
        }
        .pmp-status-pill {
            display: inline-flex;
            align-items: center;
            gap: 8px;
            padding: 6px 13px;
            border-radius: 999px;
            background: rgba(16, 185, 129, 0.12);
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
            border-radius: 10px !important;
            font-size: 12.5px !important;
            font-weight: 600 !important;
            min-height: 40px !important;
            padding: 0.45rem 0.72rem !important;
            white-space: nowrap !important;
            transition: transform 0.14s ease, border-color 0.16s ease, box-shadow 0.16s ease !important;
        }
        div[data-testid="stHorizontalBlock"] .stButton > button[kind="secondary"] {
            background: rgba(21, 31, 49, 0.82) !important;
            border: 1px solid rgba(148, 163, 184, 0.18) !important;
            color: #CBD5E1 !important;
        }
        div[data-testid="stHorizontalBlock"] .stButton > button[kind="secondary"]:hover {
            border-color: rgba(249, 115, 22, 0.65) !important;
            color: #FFFFFF !important;
            transform: translateY(-1px);
            box-shadow: 0 4px 14px rgba(0, 0, 0, 0.25) !important;
        }
        div[data-testid="stHorizontalBlock"] .stButton > button[kind="primary"] {
            background: linear-gradient(135deg, #F97316, #EA580C) !important;
            border: 1px solid #FB923C !important;
            color: #FFFFFF !important;
            box-shadow: 0 6px 20px rgba(249, 115, 22, 0.35) !important;
        }
        div[data-testid="stHorizontalBlock"] .stButton > button[kind="primary"]:hover {
            transform: translateY(-1px);
            box-shadow: 0 8px 24px rgba(249, 115, 22, 0.48) !important;
        }

        /* Cartes métriques Streamlit */
        div[data-testid="stMetric"] {
            background: rgba(20, 29, 45, 0.86);
            border: 1px solid rgba(148, 163, 184, 0.16);
            border-radius: 12px;
            padding: 0.95rem 1.15rem;
            box-shadow: 0 6px 20px rgba(0, 0, 0, 0.26);
        }
        div[data-testid="stMetric"] label {
            color: #94A3B8 !important;
            font-size: 12.5px !important;
        }
        div[data-testid="stMetric"] div[data-testid="stMetricValue"] {
            color: #F8FAFC !important;
            font-variant-numeric: tabular-nums;
        }

        /* Cartes KPI HTML */
        .pmp-kpi-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(210px, 1fr));
            gap: 14px;
            margin: 14px 0 20px 0;
        }
        .pmp-kpi-card {
            background: linear-gradient(160deg, rgba(22, 32, 50, 0.90), rgba(16, 24, 38, 0.90));
            backdrop-filter: blur(10px);
            border: 1px solid rgba(148, 163, 184, 0.17);
            border-radius: 13px;
            padding: 15px 17px;
            box-shadow: 0 6px 22px rgba(0, 0, 0, 0.28);
            transition: transform 0.16s ease, border-color 0.16s ease;
        }
        .pmp-kpi-card:hover {
            transform: translateY(-2px);
            border-color: rgba(249, 115, 22, 0.42);
        }
        .pmp-kpi-label {
            font-size: 12px;
            color: #94A3B8;
            font-weight: 600;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }
        .pmp-kpi-value {
            font-size: 25px;
            font-weight: 800;
            color: #F8FAFC;
            margin: 7px 0 8px 0;
            font-variant-numeric: tabular-nums;
        }
        .pmp-kpi-badge {
            display: inline-block;
            font-size: 11px;
            font-weight: 600;
            padding: 2.5px 9px;
            border-radius: 999px;
            background: rgba(16, 185, 129, 0.14);
            border: 1px solid rgba(16, 185, 129, 0.30);
            color: #34D399;
        }
        .pmp-kpi-badge-amber {
            background: rgba(249, 115, 22, 0.14);
            border-color: rgba(249, 115, 22, 0.34);
            color: #FB923C;
        }

        /* Hero Accueil et En-têtes de pages */
        .pmp-hero {
            position: relative;
            background:
                radial-gradient(circle at 50% 0%, rgba(249, 115, 22, 0.12) 0%, transparent 55%),
                linear-gradient(145deg, rgba(22, 32, 49, 0.92), rgba(13, 20, 33, 0.95));
            border: 1px solid rgba(148, 163, 184, 0.22);
            border-radius: 16px;
            padding: 36px 30px 28px 30px;
            text-align: center;
            box-shadow: 0 20px 48px rgba(0, 0, 0, 0.45);
            margin-bottom: 18px;
        }
        .pmp-hero-pill {
            display: inline-block;
            font-size: 11px;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.08em;
            color: #FB923C;
            background: rgba(249, 115, 22, 0.12);
            border: 1px solid rgba(249, 115, 22, 0.30);
            padding: 4px 12px;
            border-radius: 999px;
            margin-bottom: 12px;
        }
        .pmp-hero h1 {
            font-size: 33px;
            font-weight: 800;
            letter-spacing: 0.015em;
            color: #FFFFFF;
            margin: 0 0 10px 0;
        }
        .pmp-hero-sub {
            font-size: 16px;
            color: #E2E8F0;
            font-weight: 600;
            margin-bottom: 8px;
        }
        .pmp-hero-desc {
            font-size: 13.5px;
            color: #94A3B8;
            max-width: 720px;
            margin: 0 auto 4px auto;
            line-height: 1.55;
        }
        .pmp-page-banner {
            background:
                radial-gradient(circle at 90% 20%, rgba(249, 115, 22, 0.10) 0%, transparent 45%),
                linear-gradient(145deg, rgba(22, 32, 49, 0.90), rgba(14, 21, 34, 0.94));
            border: 1px solid rgba(148, 163, 184, 0.20);
            border-left: 4px solid #F97316;
            border-radius: 13px;
            padding: 16px 22px;
            margin-bottom: 16px;
            box-shadow: 0 10px 28px rgba(0, 0, 0, 0.30);
        }
        .pmp-page-banner h2 {
            font-size: 21px;
            font-weight: 800;
            color: #F8FAFC;
            margin: 0 0 4px 0;
        }
        .pmp-page-banner p {
            font-size: 13px;
            color: #94A3B8;
            margin: 0;
            line-height: 1.45;
        }

        /* Cartes génériques, modules & panneaux sombres */
        .pmp-card,
        .panneau-sombre {
            background: rgba(19, 28, 43, 0.88);
            border: 1px solid rgba(148, 163, 184, 0.18);
            border-radius: 13px;
            padding: 18px 20px;
            margin-bottom: 14px;
            box-shadow: 0 8px 24px rgba(0, 0, 0, 0.26);
            color: #E2E8F0;
            font-size: 13.5px;
            line-height: 1.55;
        }
        .pmp-card-title {
            font-size: 14.5px;
            font-weight: 700;
            color: #F8FAFC;
            margin-bottom: 10px;
            display: flex;
            align-items: center;
            gap: 8px;
        }
        .pmp-bilan-list {
            list-style: none;
            padding: 0;
            margin: 0;
        }
        .pmp-bilan-list li {
            padding: 8px 0;
            border-bottom: 1px solid rgba(148, 163, 184, 0.10);
            color: #CBD5E1;
            font-size: 13px;
        }
        .pmp-bilan-list li:last-child {
            border-bottom: none;
            padding-bottom: 0;
        }
        .pmp-bilan-list strong {
            color: #F8FAFC;
        }
        .pmp-num {
            color: #FB923C;
            font-weight: 700;
            font-variant-numeric: tabular-nums;
        }
        .pmp-module-card {
            background: linear-gradient(160deg, rgba(21, 31, 48, 0.90), rgba(15, 23, 37, 0.90));
            border: 1px solid rgba(148, 163, 184, 0.18);
            border-radius: 13px;
            padding: 18px 18px;
            min-height: 118px;
            margin-bottom: 10px;
            box-shadow: 0 6px 20px rgba(0, 0, 0, 0.22);
            transition: transform 0.16s ease, border-color 0.16s ease;
        }
        .pmp-module-card:hover {
            transform: translateY(-2px);
            border-color: rgba(249, 115, 22, 0.42);
        }
        .pmp-module-title {
            font-size: 14.5px;
            font-weight: 700;
            color: #F8FAFC;
            margin-bottom: 7px;
        }
        .pmp-module-desc {
            font-size: 12.5px;
            color: #94A3B8;
            line-height: 1.5;
        }
        .pmp-info-box {
            background: rgba(30, 58, 95, 0.30);
            border: 1px solid rgba(56, 189, 248, 0.32);
            border-left: 4px solid #38BDF8;
            border-radius: 10px;
            padding: 12px 16px;
            color: #BAE6FD;
            font-size: 12.8px;
            line-height: 1.5;
            margin: 12px 0;
        }

        /* Tableau de validation personnalisé */
        .pmp-table-wrap {
            overflow-x: auto;
            border-radius: 13px;
            border: 1px solid rgba(148, 163, 184, 0.18);
            background: rgba(17, 25, 39, 0.90);
            margin-bottom: 14px;
            box-shadow: 0 8px 24px rgba(0, 0, 0, 0.28);
        }
        table.pmp-val-table {
            width: 100%;
            border-collapse: collapse;
            font-size: 13px;
        }
        table.pmp-val-table th {
            text-align: left;
            padding: 11px 14px;
            color: #94A3B8;
            font-size: 12px;
            text-transform: uppercase;
            letter-spacing: 0.04em;
            font-weight: 700;
            border-bottom: 1px solid rgba(148, 163, 184, 0.20);
            background: rgba(13, 20, 34, 0.95);
        }
        table.pmp-val-table td {
            padding: 10px 14px;
            color: #E2E8F0;
            border-bottom: 1px solid rgba(148, 163, 184, 0.10);
        }
        table.pmp-val-table tr:hover td {
            background: rgba(30, 41, 59, 0.55);
        }
        .pill-ok {
            display: inline-block;
            padding: 2.5px 10px;
            border-radius: 999px;
            font-size: 11px;
            font-weight: 700;
            background: rgba(16, 185, 129, 0.16);
            border: 1px solid rgba(16, 185, 129, 0.40);
            color: #34D399;
        }
        .pill-warn {
            display: inline-block;
            padding: 2.5px 10px;
            border-radius: 999px;
            font-size: 11px;
            font-weight: 700;
            background: rgba(245, 158, 11, 0.16);
            border: 1px solid rgba(245, 158, 11, 0.40);
            color: #FBBF24;
        }
        .pmp-footer {
            text-align: center;
            font-size: 12px;
            color: #64748B;
            margin-top: 26px;
            padding-top: 14px;
            border-top: 1px solid rgba(148, 163, 184, 0.14);
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
