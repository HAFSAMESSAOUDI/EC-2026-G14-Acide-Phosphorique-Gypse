"""
Point d'entrée de l'interface Streamlit multipage PMP SimPro pour la simulation
et la validation du bilan matière et énergie d'une unité d'acide phosphorique
(procédé dihydrate, base PMP).

Lancement : streamlit run GUI/app.py
"""

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1] / "Python"))

_GUI_DIR = str(Path(__file__).resolve().parent)
if _GUI_DIR not in sys.path:
    sys.path.insert(0, _GUI_DIR)

import os

import streamlit as st

from core import (
    initialiser_etat,
    render_footer_pmp,
    render_header_pmp,
    render_sidebar_pmp,
)
from style import appliquer_style_commun


def main() -> None:
    """Configure la navigation multipage PMP SimPro et l'état partagé."""
    st.set_page_config(
        page_title="PMP SimPro — Acide Phosphorique (Dihydrate)",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    appliquer_style_commun()
    initialiser_etat()

    pages = {
        "accueil": st.Page(
            "pages/accueil.py",
            title="Accueil",
            icon=":material/home:",
            default=True,
        ),
        "tableau_de_bord": st.Page(
            "pages/tableau_de_bord.py",
            title="Flux (S1 à S21)",
            icon=":material/dashboard:",
        ),
        "parametres": st.Page(
            "pages/parametres.py",
            title="Paramètres",
            icon=":material/tune:",
        ),
        "flowsheet_a": st.Page(
            "pages/flowsheet_a.py",
            title="Flowsheet A",
            icon=":material/account_tree:",
        ),
        "flowsheet_b": st.Page(
            "pages/flowsheet_b.py",
            title="Flowsheet B",
            icon=":material/schema:",
        ),
        "validation": st.Page(
            "pages/validation.py",
            title="Validation PMP",
            icon=":material/verified:",
        ),
        "convergence": st.Page(
            "pages/convergence.py",
            title="Convergence Wegstein",
            icon=":material/trending_down:",
        ),
        "sensibilite": st.Page(
            "pages/sensibilite.py",
            title="Analyse de Sensibilité",
            icon=":material/analytics:",
        ),
        "export_a_propos": st.Page(
            "pages/export_a_propos.py",
            title="Export et à propos",
            icon=":material/download:",
        ),
        "abstract": st.Page(
            "pages/abstract.py",
            title="Abstract",
            icon=":material/description:",
            visibility="hidden",
        ),
    }
    st.session_state["pages"] = pages

    page_courante = st.navigation(list(pages.values()), position="hidden")

    cle_active = "accueil"
    for cle, pg in pages.items():
        if pg == page_courante:
            cle_active = cle
            break

    render_sidebar_pmp()
    render_header_pmp(cle_active)
    page_courante.run()
    render_footer_pmp()


if __name__ == "__main__":
    if st.runtime.exists():
        main()
    else:
        from streamlit.web import cli as stcli

        sys.argv = ["streamlit", "run", os.path.abspath(__file__), *sys.argv[1:]]
        sys.exit(stcli.main())
