"""
Page Tableau de bord : lancement de la simulation, 3 résultats clés calculés
dynamiquement et 6 cartes de navigation vers les pages d'analyse.
"""

import streamlit as st

from core import executer_simulation_complete, naviguer_vers, obtenir_simulation


st.title("Tableau de bord")
st.caption(
    "Pilotage de la simulation et synthèse des indicateurs clés calculés "
    "à partir des paramètres opératoires partagés."
)

col_btn, col_info = st.columns([1.2, 2.8], vertical_alignment="center")
with col_btn:
    lancer_clique = st.button(
        "Lancer la simulation",
        key="btn_lancer_sim",
        width="stretch",
    )

if lancer_clique:
    sim = executer_simulation_complete()
    st.success(
        f"Simulation exécutée avec succès (exécution n°{sim['nb_runs']}). "
        "Les résultats sont partagés sur toutes les pages."
    )
else:
    sim = obtenir_simulation()

res_a = sim["res_a"]
res_b = sim["res_b"]
df_energie = sim["df_energie"]
params_a = sim["params_a"]
params_b = sim["params_b"]

# Calcul dynamique des trois résultats clés (jamais codés en dur)
gypse_produit_th = res_a.indicateurs["gypse_forme_th"]
co2_degage_th = res_a.flux["S6"].debits_th()["CO2"]
ca3po4_2_residuel_th = res_a.flux["S9"].debits_th()["Ca3(PO4)2"]

st.subheader("Trois résultats clés de la simulation")
k1, k2, k3 = st.columns(3)
k1.metric(
    "Gypse produit (CaSO4·2H2O)",
    f"{gypse_produit_th:.2f} t/h",
    f"S5 solides : {res_a.indicateurs['teneur_solides_s5_pct']:.1f} %",
)
k2.metric(
    "CO₂ dégagé (S6)",
    f"{co2_degage_th:.2f} t/h",
    f"Conv. R2 : {params_a.conversion_r2 * 100.0:.1f} %",
)
k3.metric(
    "Ca₃(PO₄)₂ résiduel (S9)",
    f"{ca3po4_2_residuel_th:.2f} t/h",
    f"Conv. R1 : {params_a.conversion_r1 * 100.0:.1f} %",
)

with st.expander("Capacités énergétiques à la sortie de chaque bloc (E1–E8)", expanded=False):
    st.dataframe(df_energie, width="stretch", hide_index=True)

with col_info:
    hx1_txt = "activé" if params_b.activer_hx1 else "désactivé"
    st.info(
        f"Configuration active : R1 = {params_a.conversion_r1 * 100.0:.1f} %, "
        f"R2 = {params_a.conversion_r2 * 100.0:.1f} %, "
        f"H₂SO₄ (S2) = {params_a.debit_h2so4_s2_th:.1f} t/h, "
        f"Eau lavage (S7) = {params_a.debit_eau_lavage_s7_th:.1f} t/h, "
        f"HX-1 {hx1_txt}."
    )

st.divider()
st.subheader("Accès rapide aux modules")

cartes = [
    (
        "parametres",
        "Paramètres",
        "Modifier les conversions, débits d'entrée, fractions de séparation et HX-1.",
    ),
    (
        "flowsheet_a",
        "Flowsheet A",
        "Attaque, flash cooler, filtration, recyclage REC-1 et bilan énergétique A.",
    ),
    (
        "flowsheet_b",
        "Flowsheet B",
        "Évaporation sous vide, boucle de circulation, vapeur H-1 et condenseur C-1.",
    ),
    (
        "validation",
        "Validation",
        "Comparer les indicateurs calculés aux valeurs attendues et repères PMP.",
    ),
    (
        "convergence",
        "Convergence",
        "Suivre la convergence Wegstein des boucles REC-1 et S21 (< 1e-6).",
    ),
    (
        "sensibilite",
        "Sensibilité",
        "Analyser l'impact de R1, S2 et S7 sur les titres P₂O₅, gypse et vapeur.",
    ),
]

for ligne_idx in range(0, len(cartes), 3):
    cols = st.columns(3)
    for col, (cle_page, titre, description) in zip(cols, cartes[ligne_idx : ligne_idx + 3]):
        with col:
            st.markdown(
                f"""
                <div class="tdb-carte">
                    <div class="tdb-carte-titre">{titre}</div>
                    <p class="tdb-carte-desc">{description}</p>
                </div>
                """,
                unsafe_allow_html=True,
            )
            if st.button(
                f"Ouvrir {titre} →",
                key=f"btn_tdb_card_{cle_page}",
                width="stretch",
            ):
                naviguer_vers(cle_page)
