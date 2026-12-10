"""
Page Convergence : suivi de la convergence Wegstein des boucles de recyclage.
"""

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

from core import obtenir_simulation, tracer_convergence


sim = obtenir_simulation()
res_a = sim["res_a"]
res_b = sim["res_b"]

st.title("Convergence du recyclage")
st.subheader("Historique de convergence Wegstein (tolérance relative 1e-6)")

fig_conv = tracer_convergence(
    res_a.historique_convergence,
    res_b.historique_convergence,
)
st.pyplot(fig_conv, width="stretch")
plt.close(fig_conv)

col_ca, col_cb = st.columns(2)
with col_ca:
    st.markdown(f"**Section A (REC-1)** — Convergé : `{res_a.a_converge}`")
    st.dataframe(pd.DataFrame(res_a.historique_convergence), width="stretch", hide_index=True)
with col_cb:
    st.markdown(f"**Section B (Boucle S21)** — Convergé : `{res_b.a_converge}`")
    st.dataframe(pd.DataFrame(res_b.historique_convergence), width="stretch", hide_index=True)
