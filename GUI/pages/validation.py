"""
Page Validation : comparaison des résultats simulés aux valeurs attendues et repères PMP.
"""

from typing import List

import streamlit as st

from core import obtenir_simulation


sim = obtenir_simulation()
df_validation = sim["df_validation"]

st.title("Validation")
st.subheader("Tableau de validation contre valeurs attendues et repères PMP")

rows_html: List[str] = []
for _, row in df_validation.iterrows():
    badge_cls = "pill-ok" if row["statut"] == "OK" else "pill-warn"
    rows_html.append(
        f"<tr>"
        f"<td><strong>{row['indicateur']}</strong></td>"
        f"<td style='font-variant-numeric:tabular-nums'>{row['valeur calculée']}</td>"
        f"<td style='font-variant-numeric:tabular-nums'>{row['valeur attendue']}</td>"
        f"<td>{row['unité']}</td>"
        f"<td style='font-variant-numeric:tabular-nums'>{row['écart (%)']}</td>"
        f"<td><span class='{badge_cls}'>{row['statut']}</span></td>"
        f"<td>{row['repère PMP']}</td>"
        f"<td style='color:#CBD5E1'>{row['explication']}</td>"
        f"</tr>"
    )

st.markdown(
    f"""
    <div class="pmp-table-wrap">
      <table class="pmp-val-table">
        <thead>
          <tr>
            <th>Indicateur</th>
            <th>Valeur calculée</th>
            <th>Valeur attendue</th>
            <th>Unité</th>
            <th>Écart (%)</th>
            <th>Statut</th>
            <th>Repère PMP</th>
            <th>Explication</th>
          </tr>
        </thead>
        <tbody>{''.join(rows_html)}</tbody>
      </table>
    </div>
    """,
    unsafe_allow_html=True,
)
st.info(
    "Les valeurs attendues proviennent d'un bilan calculé à la main avec hypothèses simplifiées "
    "(ni issues de DWSIM ni de mesures usine). Les écarts éventuels (> 1 %) ne sont jamais forcés "
    "et sont explicités dans la colonne d'explication."
)
