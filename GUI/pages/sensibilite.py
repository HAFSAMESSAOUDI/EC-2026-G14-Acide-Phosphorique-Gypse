"""
Page Sensibilité : analyse paramétrique de R1, H2SO4 (S2) et eau de lavage (S7).
"""

import matplotlib.pyplot as plt
import streamlit as st

from core import executer_sensibilite, obtenir_simulation, tracer_sensibilite


sim = obtenir_simulation()
params_a = sim["params_a"]
params_b = sim["params_b"]

st.title("Analyse de sensibilité paramétrique")
st.write(
    "Impact de la conversion R1, du débit d'acide sulfurique (S2) et du débit d'eau de lavage (S7) "
    "sur la teneur en P2O5 (S11 et S19), la formation de gypse et la consommation de vapeur H-1."
)

sens = executer_sensibilite(params_a, params_b)
fig_sens = tracer_sensibilite(sens)
st.pyplot(fig_sens, width="stretch")
plt.close(fig_sens)
