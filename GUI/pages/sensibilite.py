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

idx_opt = int(sens["debit_h2so4"]["p2o5_s11_pct"].idxmax())
h2so4_opt = float(sens["debit_h2so4"].loc[idx_opt, "parametre"])
p2o5_opt = float(sens["debit_h2so4"].loc[idx_opt, "p2o5_s11_pct"])
st.info(
    f"Observations clés : l'optimum de teneur P₂O₅ dans S11 ({p2o5_opt:.2f} %) est atteint autour "
    f"d'un débit H₂SO₄ S2 de {h2so4_opt:.1f} t/h. La conversion R1 pilote directement la formation "
    f"de gypse S4, tandis que l'eau de lavage S7 dilue S11 et augmente la charge vapeur de H-1."
)
