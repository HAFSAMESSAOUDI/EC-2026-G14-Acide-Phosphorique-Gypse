"""
Page d'accueil PMP SimPro : hero glassmorphique, CTA de lancement,
4 cartes KPI avec sparklines SVG et 3 modules de navigation rapide.
"""

import streamlit as st

from core import naviguer_vers, obtenir_simulation


sim = obtenir_simulation()
res_a = sim["res_a"]
res_b = sim["res_b"]
params_b = sim["params_b"]

st.markdown(
    """
    <div class="pmp-hero">
      <span class="pmp-hero-pill">Procédé Dihydrate • Sections A &amp; B • DWSIM 9.0.5</span>
      <h1>BIENVENUE SUR PMP SimPro</h1>
      <div class="pmp-hero-sub">
        Plateforme Industrielle de Simulation des Bilans Matière et Énergie (Sections A &amp; B)
      </div>
      <div class="pmp-hero-desc">
        Outil de simulation, d'intégration thermique et de validation des procédés de fabrication
        d'acide phosphorique par voie humide en boucle de recyclage Wegstein — compatible DWSIM.
      </div>
    </div>
    """,
    unsafe_allow_html=True,
)

_, cta1, cta2, _ = st.columns([1.4, 1.3, 1.3, 1.4])
if cta1.button("LANCER LA SIMULATION", type="primary", width="stretch"):
    naviguer_vers("tableau_de_bord")
if cta2.button("Explorer le Flowsheet", type="secondary", width="stretch"):
    naviguer_vers("flowsheet_a")

st.markdown(
    f"""
    <div class="pmp-kpi-grid">
      <div class="pmp-kpi-card">
        <div class="pmp-kpi-label"><span>Gypse Formé (S4)</span>
          <svg width="48" height="18"><polyline fill="none" stroke="#F97316" stroke-width="2" points="2,14 14,9 26,12 38,5 46,8"/></svg>
        </div>
        <div class="pmp-kpi-value">{res_a.indicateurs['gypse_forme_th']:.2f} t/h</div>
        <span class="pmp-kpi-badge">● Nominal</span>
      </div>
      <div class="pmp-kpi-card">
        <div class="pmp-kpi-label"><span>Acide 28% P₂O₅ (S11)</span>
          <svg width="48" height="18"><polyline fill="none" stroke="#FB923C" stroke-width="2" points="2,15 15,10 28,12 38,6 46,4"/></svg>
        </div>
        <div class="pmp-kpi-value">{res_a.indicateurs['acide_28_th']:.2f} t/h</div>
        <span class="pmp-kpi-badge">● Cible atteinte ({res_a.indicateurs['teneur_p2o5_s11_pct']:.1f}%)</span>
      </div>
      <div class="pmp-kpi-card">
        <div class="pmp-kpi-label"><span>Acide 52.5% P₂O₅</span>
          <svg width="48" height="18"><polyline fill="none" stroke="#EF4444" stroke-width="2" points="2,15 16,12 30,8 46,3"/></svg>
        </div>
        <div class="pmp-kpi-value">{res_b.indicateurs['acide_52_5_total_th']:.2f} t/h</div>
        <span class="pmp-kpi-badge">● {params_b.nb_echelons} échelons</span>
      </div>
      <div class="pmp-kpi-card">
        <div class="pmp-kpi-label"><span>Rendement global P₂O₅</span>
          <svg width="48" height="18"><polyline fill="none" stroke="#F59E0B" stroke-width="2" points="2,13 18,9 32,7 46,5"/></svg>
        </div>
        <div class="pmp-kpi-value">{res_a.indicateurs['rendement_p2o5_pct']:.1f} %</div>
        <span class="pmp-kpi-badge">● Boucles convergées</span>
      </div>
    </div>
    """,
    unsafe_allow_html=True,
)

m1, m2, m3 = st.columns(3)
with m1:
    st.markdown(
        """
        <div class="pmp-module-card">
          <div class="pmp-module-title">🔀 Module 1 : Simulation des Flux</div>
          <div class="pmp-module-desc">Suivi complet des débits, températures, pressions, concentrations et capacités énergétiques (S1 à S21).</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    if st.button("Ouvrir Flux & Énergie", key="mod1", width="stretch"):
        naviguer_vers("tableau_de_bord")

with m2:
    st.markdown(
        """
        <div class="pmp-module-card">
          <div class="pmp-module-title">⚙️ Module 2 : Flowsheet Style DWSIM</div>
          <div class="pmp-module-desc">Sections A (Attaque &amp; Filtration) et B (Concentration sous vide) avec courants d'énergie E1–E12.</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    if st.button("Ouvrir Flowsheet DWSIM", key="mod2", width="stretch"):
        naviguer_vers("flowsheet_a")

with m3:
    st.markdown(
        """
        <div class="pmp-module-card">
          <div class="pmp-module-title">📊 Module 3 : Validation &amp; Convergence</div>
          <div class="pmp-module-desc">Confrontation aux résultats DWSIM / repères PMP et suivi de convergence Wegstein.</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    if st.button("Ouvrir Validation PMP", key="mod3", width="stretch"):
        naviguer_vers("validation")

st.write("")
c_abs, c_par, _ = st.columns([1.2, 1.2, 3.6])
with c_abs:
    if st.button("Abstract du procédé →", key="btn_accueil_abstract", width="stretch"):
        naviguer_vers("abstract")
with c_par:
    if st.button("Paramètres détaillés →", key="btn_accueil_params", width="stretch"):
        naviguer_vers("parametres")
