"""
Page Paramètres : saisie des paramètres opératoires et hypothèses de séparation
partagés avec toutes les pages via st.session_state.
"""

import streamlit as st

from core import (
    executer_simulation_complete,
    initialiser_etat,
    parametres_defaut_dict,
)


initialiser_etat()
cfg = st.session_state["params"]

st.title("Paramètres opératoires")
st.caption(
    "Les paramètres définis ici sont partagés entre toutes les pages "
    "et mettent à jour les bilans des Flowsheets A et B."
)

col_a, col_b = st.columns(2)

with col_a:
    st.subheader("Réactions & Alimentation (Section A)")
    conv_r1_pct = st.slider(
        "Conversion R1 — Ca3(PO4)2 (%)",
        75.0,
        100.0,
        float(cfg["conv_r1_pct"]),
        0.5,
    )
    conv_r2_pct = st.slider(
        "Conversion R2 — CaCO3 (%)",
        80.0,
        100.0,
        float(cfg["conv_r2_pct"]),
        0.5,
    )
    debit_h2so4 = st.number_input(
        "Débit H2SO4 dans S2 (t/h)",
        min_value=80.0,
        max_value=240.0,
        value=float(cfg["debit_h2so4"]),
        step=1.0,
    )
    debit_s7 = st.number_input(
        "Eau de lavage S7 (t/h)",
        min_value=100.0,
        max_value=320.0,
        value=float(cfg["debit_s7"]),
        step=1.0,
    )

with col_b:
    st.subheader("Concentration (Section B)")
    activer_hx1 = st.toggle(
        "Activer le préchauffeur HX-1",
        value=bool(cfg["activer_hx1"]),
    )

    st.subheader("Fractions de séparation (Section A)")
    with st.expander("FC-1, SEP-1 et SEP-2", expanded=True):
        fc1_h2o = st.slider(
            "FC-1 : fraction H2O vers S6 (%)",
            5.0,
            25.0,
            float(cfg["fc1_h2o"]),
            0.1,
        )
        sep1_h3po4 = st.slider(
            "SEP-1 : H3PO4 vers gâteau S9 (%)",
            0.5,
            10.0,
            float(cfg["sep1_h3po4"]),
            0.05,
        )
        sep1_h2so4 = st.slider(
            "SEP-1 : H2SO4 vers gâteau S9 (%)",
            0.5,
            10.0,
            float(cfg["sep1_h2so4"]),
            0.05,
        )
        sep1_h2o = st.slider(
            "SEP-1 : H2O vers gâteau S9 (%)",
            5.0,
            30.0,
            float(cfg["sep1_h2o"]),
            0.1,
        )
        sep2_h3po4 = st.slider(
            "SEP-2 : H3PO4 vers produit S11 (%)",
            15.0,
            50.0,
            float(cfg["sep2_h3po4"]),
            0.1,
        )
        sep2_h2so4 = st.slider(
            "SEP-2 : H2SO4 vers produit S11 (%)",
            15.0,
            50.0,
            float(cfg["sep2_h2so4"]),
            0.1,
        )
        sep2_h2o = st.slider(
            "SEP-2 : H2O vers produit S11 (%)",
            10.0,
            45.0,
            float(cfg["sep2_h2o"]),
            0.1,
        )

nouveaux_params = {
    "conv_r1_pct": conv_r1_pct,
    "conv_r2_pct": conv_r2_pct,
    "debit_h2so4": debit_h2so4,
    "debit_s7": debit_s7,
    "fc1_h2o": fc1_h2o,
    "sep1_h3po4": sep1_h3po4,
    "sep1_h2so4": sep1_h2so4,
    "sep1_h2o": sep1_h2o,
    "sep2_h3po4": sep2_h3po4,
    "sep2_h2so4": sep2_h2so4,
    "sep2_h2o": sep2_h2o,
    "activer_hx1": activer_hx1,
}

# Synchronisation automatique de l'état partagé si un réglage a changé
if nouveaux_params != st.session_state["params"]:
    st.session_state["params"] = nouveaux_params
    executer_simulation_complete()

st.divider()
col_act1, col_act2 = st.columns([1.4, 1.4])
with col_act1:
    if st.button(
        "Appliquer et lancer la simulation",
        key="btn_appliquer_params",
        width="stretch",
    ):
        st.session_state["params"] = nouveaux_params
        sim = executer_simulation_complete()
        st.success(f"Paramètres appliqués et simulation exécutée (n°{sim['nb_runs']}).")

with col_act2:
    if st.button("Réinitialiser aux valeurs nominales", width="stretch"):
        st.session_state["params"] = parametres_defaut_dict()
        executer_simulation_complete()
        st.rerun()
