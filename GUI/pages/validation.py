"""
Page Validation : comparaison des résultats simulés aux résultats DWSIM et repères PMP.
"""

import streamlit as st

from core import obtenir_simulation, render_page_banner, render_validation_html


sim = obtenir_simulation()
df_validation = sim["df_validation_dwsim"]
nb_ok = int((df_validation["statut"] == "OK").sum())
nb_tot = len(df_validation)

render_page_banner(
    "Validation DWSIM & Repères PMP",
    f"Tableau comparatif en temps réel contre la simulation de référence DWSIM 9.0.5 "
    f"({nb_ok}/{nb_tot} indicateurs conformes sous le seuil de 1 %).",
)

render_validation_html(df_validation)

st.markdown(
    """
    <div class="pmp-info-box">
      <strong>Note méthodologique :</strong> La colonne « Résultat DWSIM » reprend les valeurs issues
      de la simulation DWSIM de référence et les compare en temps réel aux grandeurs calculées
      par le modèle Python (statut <strong>OK</strong> si |écart| &lt; 1 %).
    </div>
    """,
    unsafe_allow_html=True,
)
