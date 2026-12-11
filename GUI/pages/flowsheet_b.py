"""
Page Flowsheet B : calculs, bilans matière et énergie et schéma de la Section B.
"""

import streamlit as st

from core import obtenir_simulation, render_page_banner, render_schema_flowsheet


sim = obtenir_simulation()
res_a = sim["res_a"]
res_b = sim["res_b"]
df_flux = sim["df_flux"]
df_energie = sim["df_energie"]
activer_hx1 = sim["activer_hx1"]

render_page_banner(
    "Flowsheet B — Concentration sous vide",
    "Section B (1 échelon sur 4) : préchauffeur optionnel HX-1, mélangeur MIX-3, "
    "évaporateur EV-1, séparateur, réchauffeur vapeur H-1 et condenseur C-1.",
)

# Indicateurs clés Section B
c1, c2, c3, c4 = st.columns(4)
c1.metric(
    "Acide 52.5 % (4 échelons)",
    f"{res_b.indicateurs['acide_52_5_total_th']:.2f} t/h",
    f"{res_b.indicateurs['teneur_p2o5_s19_pct']:.2f} % P2O5",
)
c2.metric(
    "Vapeur H-1 / échelon",
    f"{res_b.indicateurs['vapeur_h1_echelon_th']:.2f} t/h",
    f"{res_b.indicateurs['q_h1_mw']:.2f} MW",
)
c3.metric(
    "Eau évaporée (4 échelons)",
    f"{res_b.indicateurs['eau_evaporee_total_th']:.2f} t/h",
    f"T_EV1 = {res_b.indicateurs['t_ev1_c']:.1f} °C",
)
c4.metric(
    "Condenseur C-1",
    f"{res_b.indicateurs['q_c1_mw']:.2f} MW",
    f"Eau de mer : {res_b.indicateurs['eau_mer_c1_th']:.0f} t/h",
)

etat_hx1 = "activé" if activer_hx1 else "désactivé"
st.markdown(
    f"""
    <div class="pmp-card">
      <div class="pmp-card-title">⚡ Bilan énergétique — Section B (1 échelon / 4)</div>
      <ul class="pmp-bilan-list">
        <li>
          <strong>Préchauffeur HX-1</strong> ({etat_hx1}) :
          Q<sub>HX1</sub> = <span class="pmp-num">{res_b.indicateurs['q_hx1_mw']:.2f} MW</span> |
          S15 à <span class="pmp-num">{res_b.indicateurs['t_s15_c']:.2f} °C</span>
        </li>
        <li>
          <strong>Évaporateur EV-1 (E6)</strong> :
          Q<sub>evap</sub> = <span class="pmp-num">{res_b.infos_ev1['q_evap_kw']:.1f} kW</span>
          (<span class="pmp-num">{res_b.infos_ev1['q_evap_mw']:.2f} MW</span>)
        </li>
        <li>
          <strong>Réchauffeur H-1 (E7)</strong> :
          Q<sub>H1</sub> = <span class="pmp-num">{res_b.indicateurs['q_h1_mw']:.2f} MW</span> |
          vapeur 3 bar = <span class="pmp-num">{res_b.indicateurs['vapeur_h1_echelon_th']:.2f} t/h</span>
          ({res_b.indicateurs['vapeur_h1_total_th']:.2f} t/h sur 4 échelons)
        </li>
        <li>
          <strong>Condenseur C-1 (E8, 0.101 bar → 40 °C)</strong> :
          Q<sub>C1</sub> = <span class="pmp-num">-{res_b.indicateurs['q_c1_mw']:.2f} MW</span> |
          eau de mer (ΔT = 10 K) = <span class="pmp-num">{res_b.indicateurs['eau_mer_c1_th']:.0f} t/h</span>
        </li>
      </ul>
    </div>
    """,
    unsafe_allow_html=True,
)

st.subheader("Tableau des flux Section B (S14 à S21 et condensat C-1)")
df_flux_b = df_flux[df_flux["Section"] == "B"]
st.dataframe(df_flux_b, width="stretch", hide_index=True)

st.subheader("Capacités énergétiques par bloc — Section B (1 échelon / 4)")
df_energie_b = df_energie[df_energie["Section"].str.startswith("B")]
st.dataframe(df_energie_b, width="stretch", hide_index=True)

render_schema_flowsheet(res_a, res_b, activer_hx1)
