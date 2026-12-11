"""
Page Export et à propos : export Excel complet des bilans et présentation du projet.
"""

import streamlit as st

from core import generer_excel_bytes, obtenir_simulation


sim = obtenir_simulation()
df_flux = sim["df_flux"]
df_energie = sim["df_energie"]
df_validation = sim["df_validation"]
params_a = sim["params_a"]
params_b = sim["params_b"]

st.title("Export et à propos")

st.subheader("Export du bilan complet (.xlsx)")
st.write(
    "Téléchargez le classeur Excel regroupant les quatre onglets issus de la simulation courante : "
    "`Flux_S1_S21`, `Energie_Blocs`, `Validation` et `Parametres`."
)

excel_bytes = generer_excel_bytes(df_flux, df_validation, params_a, params_b, df_energie=df_energie)
st.download_button(
    label="Exporter le bilan Excel (.xlsx)",
    data=excel_bytes,
    file_name="bilan_acide_phosphorique_PMP.xlsx",
    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    width="stretch",
)

with st.expander("Aperçu du tableau complet des flux (S1 à S21)", expanded=False):
    st.dataframe(df_flux, width="stretch", hide_index=True)

with st.expander("Aperçu des capacités énergétiques par bloc (E1–E8)", expanded=False):
    st.dataframe(df_energie, width="stretch", hide_index=True)

st.divider()
st.subheader("À propos du projet")
st.markdown(
    """
    <div class="panneau-sombre">
        <strong>Unité d'acide phosphorique par voie humide (procédé dihydrate, base PMP)</strong><br><br>
        <strong>Projet G14 · EC 2026</strong> — Intégration de la cristallisation du gypse et de la
        concentration par évaporation dans la production d'acide phosphorique par voie humide.<br><br>
        <strong>Méthodologie :</strong>
        <ul>
            <li>Modélisation des bilans matière et énergie des <strong>Sections A</strong> (attaque, flash cooler, lavage, filtration, recyclage REC-1) et <strong>B</strong> (concentration sous vide à 4 échelons, boucle de circulation, HX-1, H-1, C-1).</li>
            <li>Propriétés thermodynamiques vapeur/condensats calculées via <strong>CoolProp</strong>.</li>
            <li>Résolution des boucles de recyclage par accélération de <strong>Wegstein</strong> (tolérance relative 1e-6).</li>
            <li>Validation croisée avec les bilans DWSIM et les repères PMP.</li>
        </ul>
    </div>
    """,
    unsafe_allow_html=True,
)
