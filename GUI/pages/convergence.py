"""
Page Convergence : suivi de la convergence Wegstein des boucles de recyclage.
"""

import pandas as pd
import streamlit as st

from core import (
    obtenir_simulation,
    render_page_banner,
    render_pyplot_inline,
    tracer_convergence,
)


sim = obtenir_simulation()
res_a = sim["res_a"]
res_b = sim["res_b"]

render_page_banner(
    "Convergence Wegstein",
    "Suivi de la décroissance de l'erreur relative sur les boucles de recyclage REC-1 (Section A) "
    "et S21 (Section B) sous la tolérance 1e-6.",
)

fig_conv = tracer_convergence(
    res_a.historique_convergence,
    res_b.historique_convergence,
)
render_pyplot_inline(fig_conv)

col_ca, col_cb = st.columns(2)
with col_ca:
    badge_a = "pill-ok" if res_a.a_converge else "pill-warn"
    etat_a = "Convergé" if res_a.a_converge else "Non convergé"
    st.markdown(
        f"""
        <div class="pmp-card" style="padding:12px 16px;margin-bottom:10px;">
          <div class="pmp-card-title" style="margin:0;justify-content:space-between;">
            <span>Section A — Boucle REC-1 (S13 = S12)</span>
            <span class="{badge_a}">{etat_a} ({len(res_a.historique_convergence)} itér.)</span>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.dataframe(pd.DataFrame(res_a.historique_convergence), width="stretch", hide_index=True)

with col_cb:
    badge_b = "pill-ok" if res_b.a_converge else "pill-warn"
    etat_b = "Convergé" if res_b.a_converge else "Non convergé"
    st.markdown(
        f"""
        <div class="pmp-card" style="padding:12px 16px;margin-bottom:10px;">
          <div class="pmp-card-title" style="margin:0;justify-content:space-between;">
            <span>Section B — Boucle de circulation S21</span>
            <span class="{badge_b}">{etat_b} ({len(res_b.historique_convergence)} itér.)</span>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.dataframe(pd.DataFrame(res_b.historique_convergence), width="stretch", hide_index=True)
