"""
Page Validation : comparaison des résultats simulés aux valeurs attendues et repères PMP.
"""

import streamlit as st

from core import obtenir_simulation


sim = obtenir_simulation()
df_validation = sim["df_validation"]

st.title("Validation")
st.subheader("Tableau de validation contre valeurs attendues et repères PMP")
st.dataframe(df_validation, width="stretch", hide_index=True)
st.info(
    "Les valeurs attendues proviennent d'un bilan calculé à la main avec hypothèses simplifiées "
    "(ni issues de DWSIM ni de mesures usine). Les écarts éventuels (> 1 %) ne sont jamais forcés "
    "et sont explicités dans la colonne d'explication."
)
