"""
Page Flowsheet A : calculs, bilans matière et énergie et schéma de la Section A.
"""

import streamlit as st

from core import obtenir_simulation, render_page_banner, render_schema_flowsheet


sim = obtenir_simulation()
res_a = sim["res_a"]
res_b = sim["res_b"]
ea = sim["ea"]
df_flux = sim["df_flux"]
df_energie = sim["df_energie"]
activer_hx1 = sim["activer_hx1"]

render_page_banner(
    "Flowsheet A — Attaque, cristallisation et filtration",
    "Section A : mélangeur MIX-1, réacteur d'attaque R-1, refroidisseur flash FC-1, "
    "lavage MIX-2, filtration SEP-1, répartition SEP-2 et boucle de recyclage REC-1.",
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

st.markdown(
    f"""
    <div class="pmp-card">
      <div class="pmp-card-title">⚡ Bilan énergétique et global — Section A</div>
      <ul class="pmp-bilan-list">
        <li>
          <strong>Réacteur R-1</strong> :
          Q<sub>rxn</sub> = <span class="pmp-num">{res_a.infos_reacteur['q_rxn_mw']:.2f} MW</span> |
          Q<sub>net</sub> (E1) = <span class="pmp-num">{ea['R-1']['q_total_mw']:.2f} MW</span>
          (ΔH<sub>r1</sub> = {res_a.infos_reacteur['dhr1_kj_mol']:.1f} kJ/mol,
          ΔH<sub>r2</sub> = {res_a.infos_reacteur['dhr2_kj_mol']:.1f} kJ/mol)
        </li>
        <li>
          <strong>Flash Cooler FC-1 (E2)</strong> :
          sensible <span class="pmp-num">{ea['FC-1']['q_sensible_kw']:.1f} kW</span> |
          latente flash S6 <span class="pmp-num">+{ea['FC-1']['q_latente_vap_kw']:.1f} kW</span>
        </li>
        <li>
          <strong>Séparateurs SEP-1 (E4) &amp; SEP-2 (E5)</strong> :
          SEP-1 = <span class="pmp-num">{ea['SEP-1']['q_sensible_kw']:.1f} kW</span> |
          SEP-2 = <span class="pmp-num">{ea['SEP-2']['q_sensible_kw']:.1f} kW</span>
        </li>
        <li>
          <strong>Bilan matière global Section A</strong> :
          entrées <span class="pmp-num">{res_a.indicateurs['entrees_totales_th']:.2f} t/h</span> |
          sorties <span class="pmp-num">{res_a.indicateurs['sorties_totales_th']:.2f} t/h</span>
          (écart {res_a.indicateurs['ecart_bilan_global_th']:.4f} t/h)
        </li>
        <li>
          <strong>Pertes P₂O₅ gâteau S9</strong> :
          <span class="pmp-num">{res_a.indicateurs['p2o5_soluble_gateau_th']:.2f} t/h</span> soluble +
          <span class="pmp-num">{res_a.indicateurs['p2o5_inattaque_gateau_th']:.2f} t/h</span> inattaqué =
          <span class="pmp-num">{res_a.indicateurs['p2o5_total_perdu_gateau_th']:.2f} t/h</span>
        </li>
      </ul>
    </div>
    """,
    unsafe_allow_html=True,
)

st.subheader("Tableau des flux Section A (S1 à S13)")
df_flux_a = df_flux[df_flux["Section"] == "A"]
st.dataframe(df_flux_a, width="stretch", hide_index=True)

st.subheader("Capacités énergétiques par bloc — Section A (E1–E5)")
df_energie_a = df_energie[df_energie["Section"] == "A"]
st.dataframe(df_energie_a, width="stretch", hide_index=True)

render_schema_flowsheet(res_a, res_b, activer_hx1)
