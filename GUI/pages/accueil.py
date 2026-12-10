"""
Page d'accueil conforme à la maquette : présentation du projet en deux colonnes
et bandeau de navigation rapide vers les Flowsheets A/B et les 6 modules.
"""

import streamlit as st

from core import ASSETS_DIR, naviguer_vers


IMAGE_USINE = ASSETS_DIR / "usine_h3po4.jpg"

# Partie haute en deux colonnes
col_gauche, col_droite = st.columns([1.0, 1.12], gap="large", vertical_alignment="center")

with col_gauche:
    st.markdown(
        """
        <div class="accueil-eyebrow">PROJET G14 · EC 2026</div>
        <h1 class="accueil-titre">Production d'acide phosphorique</h1>
        <div class="accueil-filet"></div>
        <div class="accueil-label">RÉSUMÉ</div>
        <p class="accueil-resume">
            Ce projet simule la production d'acide phosphorique (H₃PO₄) par voie humide :
            la roche phosphatée, riche en Ca₃(PO₄)₂, est attaquée par l'acide sulfurique
            (H₂SO₄), ce qui libère l'acide phosphorique et forme du gypse (CaSO₄), séparé
            puis lavé à l'eau. Le CaCO₃ réagit aussi et dégage du CO₂, puis l'acide est
            concentré dans un évaporateur chauffé à la vapeur. Deux schémas, A et B, sont
            modélisés dans DWSIM puis reproduits en Python pour comparer leurs bilans de
            matière et valider les résultats.
        </p>
        """,
        unsafe_allow_html=True,
    )
    if st.button("Abstract →", key="btn_accueil_abstract"):
        naviguer_vers("abstract")

with col_droite:
    if IMAGE_USINE.exists():
        st.image(str(IMAGE_USINE), width="stretch")

# Partie basse : bandeau bleu foncé avec filet vert en haut
with st.container(key="bandeau_accueil"):
    st.markdown(
        '<div class="bandeau-label">SCHÉMAS DE PROCÉDÉ (FLOWSHEETS)</div>',
        unsafe_allow_html=True,
    )

    col_fs_a, col_fs_b = st.columns(2, gap="medium")
    with col_fs_a:
        if st.button(
            "**Flowsheet A**  →\n\nSchéma de procédé A et bilans de matière",
            key="btn_accueil_flowsheet_a",
            width="stretch",
        ):
            naviguer_vers("flowsheet_a")

    with col_fs_b:
        if st.button(
            "**Flowsheet B**  →\n\nSchéma de procédé B et bilans de matière",
            key="btn_accueil_flowsheet_b",
            width="stretch",
        ):
            naviguer_vers("flowsheet_b")

    st.write("")

    boutons_secondaires = [
        ("Tableau de bord", "btn_accueil_tdb", "tableau_de_bord"),
        ("Paramètres", "btn_accueil_params", "parametres"),
        ("Validation", "btn_accueil_val", "validation"),
        ("Convergence", "btn_accueil_conv", "convergence"),
        ("Sensibilité", "btn_accueil_sens", "sensibilite"),
        ("Export et à propos", "btn_accueil_export", "export_a_propos"),
    ]
    cols_nav = st.columns(len(boutons_secondaires), gap="small")
    for col, (libelle, cle_btn, cle_page) in zip(cols_nav, boutons_secondaires):
        with col:
            if st.button(libelle, key=cle_btn, width="stretch"):
                naviguer_vers(cle_page)
