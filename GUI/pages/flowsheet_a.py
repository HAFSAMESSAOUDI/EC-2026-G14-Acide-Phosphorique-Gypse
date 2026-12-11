"""
Page Flowsheet A : calculs, bilans matière et énergie et schéma de la Section A.
"""

import matplotlib.pyplot as plt
import streamlit as st

from core import obtenir_simulation, tracer_schema_flowsheet


sim = obtenir_simulation()
res_a = sim["res_a"]
res_b = sim["res_b"]
df_flux = sim["df_flux"]
df_energie = sim["df_energie"]
activer_hx1 = sim["activer_hx1"]

st.title("Flowsheet A — Attaque, cristallisation et filtration")
st.caption(
    "Section A : mélangeur MIX-1, réacteur d'attaque R-1, refroidisseur flash FC-1, "
    "lavage MIX-2, filtration SEP-1, répartition SEP-2 et boucle de recyclage REC-1."
)

# Indicateurs clés Section A
c1, c2, c3, c4 = st.columns(4)
c1.metric("Gypse formé (S4)", f"{res_a.indicateurs['gypse_forme_th']:.2f} t/h")
c2.metric(
    "Acide 28 % P2O5 (S11)",
    f"{res_a.indicateurs['acide_28_th']:.2f} t/h",
    f"{res_a.indicateurs['teneur_p2o5_s11_pct']:.2f} % P2O5",
)
c3.metric(
    "Pertes P2O5 gâteau S9",
    f"{res_a.indicateurs['p2o5_total_perdu_gateau_th']:.2f} t/h",
    f"Rdt P2O5 {res_a.indicateurs['rendement_p2o5_pct']:.1f} %",
)
c4.metric(
    "CO₂ dégagé (S6)",
    f"{res_a.flux['S6'].debits_th()['CO2']:.2f} t/h",
    f"Solides S5 : {res_a.indicateurs['teneur_solides_s5_pct']:.1f} %",
)

st.subheader("Bilan énergétique et global Section A")
st.write(
    f"- Réacteur **R-1** : **Q_rxn = {res_a.infos_reacteur['q_rxn_mw']:.2f} MW** | "
    f"**Q_net (E1) = {res_a.bilans_energie_blocs['R-1']['q_total_mw']:.2f} MW** "
    f"(ΔHr1 = {res_a.infos_reacteur['dhr1_kj_mol']:.1f} kJ/mol, "
    f"ΔHr2 = {res_a.infos_reacteur['dhr2_kj_mol']:.1f} kJ/mol)"
)
st.write(
    f"- Flash Cooler **FC-1 (E2)** : sensible **{res_a.bilans_energie_blocs['FC-1']['q_sensible_kw']:.1f} kW** | "
    f"latente flash S6 **+{res_a.bilans_energie_blocs['FC-1']['q_latente_vap_kw']:.1f} kW**"
)
st.write(
    f"- Séparateur **SEP-1 (E4)** : **{res_a.bilans_energie_blocs['SEP-1']['q_sensible_kw']:.1f} kW** | "
    f"**SEP-2 (E5)** : **{res_a.bilans_energie_blocs['SEP-2']['q_sensible_kw']:.1f} kW**"
)
st.write(
    f"- Bilan global Section A : entrées **{res_a.indicateurs['entrees_totales_th']:.2f} t/h** "
    f"| sorties **{res_a.indicateurs['sorties_totales_th']:.2f} t/h** "
    f"(écart {res_a.indicateurs['ecart_bilan_global_th']:.4f} t/h)"
)
st.write(
    f"- Pertes P2O5 gâteau S9 : **{res_a.indicateurs['p2o5_soluble_gateau_th']:.2f} t/h** soluble "
    f"+ **{res_a.indicateurs['p2o5_inattaque_gateau_th']:.2f} t/h** inattaqué "
    f"= **{res_a.indicateurs['p2o5_total_perdu_gateau_th']:.2f} t/h**"
)

st.subheader("Tableau des flux Section A (S1 à S13)")
df_flux_a = df_flux[df_flux["Section"] == "A"]
st.dataframe(df_flux_a, width="stretch", hide_index=True)

st.subheader("Capacités énergétiques par bloc — Section A (E1–E5)")
df_energie_a = df_energie[df_energie["Section"] == "A"]
st.dataframe(df_energie_a, width="stretch", hide_index=True)

st.subheader("Schéma du procédé (Style DWSIM — Sections A et B)")
fig_schema = tracer_schema_flowsheet(res_a, res_b, activer_hx1)
st.pyplot(fig_schema, width="stretch")
plt.close(fig_schema)
