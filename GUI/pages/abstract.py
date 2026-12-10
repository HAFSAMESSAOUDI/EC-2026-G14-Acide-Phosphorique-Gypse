"""
Page Abstract : description détaillée du procédé de production d'acide phosphorique
et de cristallisation du gypse, avec équipements, réactions et flux.
"""

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

from core import naviguer_vers, obtenir_simulation, tracer_schema_flowsheet


sim = obtenir_simulation()
res_a = sim["res_a"]
res_b = sim["res_b"]
activer_hx1 = sim["activer_hx1"]

col_retour, col_titre = st.columns([1.2, 4.8], vertical_alignment="center")
with col_retour:
    if st.button("← Retour à l'accueil", key="btn_abstract_retour", width="stretch"):
        naviguer_vers("accueil")
with col_titre:
    st.title("Abstract — Procédé détaillé")

st.caption(
    "Production d'acide phosphorique par voie humide (procédé dihydrate, base PMP) : "
    "attaque acide, cristallisation du gypse, filtration et concentration sous vide."
)

st.markdown(
    """
    <div class="panneau-sombre">
        <h3 style="margin-top:0; color:#A8D13D;">1. Principe général du procédé (voie humide — dihydrate)</h3>
        <p style="margin-bottom:0.6rem;">
            La fabrication industrielle d'acide phosphorique (<strong>H₃PO₄</strong>) par voie humide consiste à attaquer
            une roche phosphatée broyée (riche en phosphate tricalcique <strong>Ca₃(PO₄)₂</strong>, accompagnée de
            carbonates <strong>CaCO₃</strong> et de silice inerte <strong>SiO₂</strong>) par de l'acide sulfurique concentré
            (<strong>H₂SO₄</strong>). Cette attaque libère l'acide phosphorique en phase liquide et précipite le calcium
            sous forme de sulfate de calcium dihydraté (<strong>gypse, CaSO₄·2H₂O</strong>).
        </p>
        <p style="margin-bottom:0;">
            Le procédé se décompose en deux grandes sections complémentaires :
            <strong>la Section A</strong> (attaque, cristallisation du gypse, refroidissement flash, lavage et filtration
            produisant un acide faible à ~28 % P₂O₅) et <strong>la Section B</strong> (concentration sous vide en 4 échelons
            parallèles jusqu'à un acide marchand à ~52,5 % P₂O₅).
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

col_r1, col_r2 = st.columns(2)
with col_r1:
    st.markdown(
        """
        <div class="panneau-sombre">
            <h4 style="margin-top:0; color:#A8D13D;">2. Réactions chimiques (Réacteur R-1)</h4>
            <p><strong>Réaction principale R1 — Attaque du phosphate (conversion nominale 95 %) :</strong></p>
            <code>Ca₃(PO₄)₂ + 3 H₂SO₄ + 6 H₂O → 2 H₃PO₄ + 3 CaSO₄·2H₂O</code>
            <p style="margin-top:0.8rem;"><strong>Réaction secondaire R2 — Attaque des carbonates (conversion nominale 100 %) :</strong></p>
            <code>CaCO₃ + H₂SO₄ + H₂O → CaSO₄·2H₂O + CO₂ ↑</code>
            <p style="margin-top:0.8rem; margin-bottom:0;">
                Les deux réactions sont fortement exothermiques (maintien isotherme de R-1 à <strong>78 °C</strong>
                et évacuation thermique assurée par le refroidisseur flash <strong>FC-1</strong>).
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

with col_r2:
    st.markdown(
        """
        <div class="panneau-sombre">
            <h4 style="margin-top:0; color:#A8D13D;">3. Matières premières & courants principaux</h4>
            <ul style="margin-bottom:0;">
                <li><strong>S1 (Pulpe de roche phosphatée, 25 °C)</strong> : 142,6 t/h Ca₃(PO₄)₂, 34,1 t/h CaCO₃, 34,0 t/h SiO₂, 122,3 t/h H₂O.</li>
                <li><strong>S2 (Acide sulfurique, 60 °C)</strong> : 164,0 t/h H₂SO₄ concentré + 2,5 t/h H₂O.</li>
                <li><strong>S7 (Eau de lavage du gâteau, 60 °C)</strong> : 200,4 t/h H₂O.</li>
                <li><strong>Sorties Section A</strong> : gaz/vapeur <strong>S6</strong> (CO₂ + vapeur d'eau), gâteau de gypse <strong>S9</strong>, acide 28 % P₂O₅ <strong>S11</strong>.</li>
                <li><strong>Sorties Section B (4 échelons)</strong> : vapeur évaporée condensée en <strong>C-1</strong> et acide concentré 52,5 % P₂O₅ (<strong>S19</strong>).</li>
            </ul>
        </div>
        """,
        unsafe_allow_html=True,
    )

st.subheader("4. Équipements et opérations unitaires en détail")

equipements_a = [
    {
        "Équipement": "MIX-1",
        "Section": "A — Attaque",
        "Conditions": "Adiabatique, 1.013 bar",
        "Entrées": "S1 (roche), S2 (H₂SO₄), S13 (recyclage)",
        "Sorties": "S3",
        "Rôle détaillé": "Mélange initial de la pulpe de phosphate, de l'acide sulfurique et de l'acide faible recyclé REC-1 avant entrée dans le réacteur.",
    },
    {
        "Équipement": "R-1",
        "Section": "A — Attaque & cristallisation",
        "Conditions": "Isotherme 78 °C, 1.013 bar",
        "Entrées": "S3",
        "Sorties": "S4 (bouillie + CO₂)",
        "Rôle détaillé": "Réacteur agité où se déroulent R2 (neutralisation CaCO₃) puis R1 (attaque Ca₃(PO₄)₂) et la cristallisation du gypse CaSO₄·2H₂O.",
    },
    {
        "Équipement": "FC-1",
        "Section": "A — Refroidissement flash",
        "Conditions": "75 °C, 0.38 bar (sous vide)",
        "Entrées": "S4",
        "Sorties": "S6 (tête gaz), S5 (pied bouillie)",
        "Rôle détaillé": "Évacue 100 % du CO₂ dégagé et vaporise une fraction d'eau (~11.2 %) pour refroidir la bouillie de 78 °C à 75 °C.",
    },
    {
        "Équipement": "MIX-2",
        "Section": "A — Lavage",
        "Conditions": "60–75 °C, 1.013 bar",
        "Entrées": "S5, S7 (eau de lavage)",
        "Sorties": "S8",
        "Rôle détaillé": "Mélange la bouillie avec l'eau de lavage S7 pour récupérer l'acide phosphorique soluble avant filtration.",
    },
    {
        "Équipement": "SEP-1",
        "Section": "A — Filtration",
        "Conditions": "65 °C, 1.013 bar",
        "Entrées": "S8",
        "Sorties": "S9 (gâteau), S10 (filtrat)",
        "Rôle détaillé": "Filtre séparant 100 % des solides (gypse CaSO₄·2H₂O, SiO₂, Ca₃(PO₄)₂ résiduel) vers le gâteau S9 et le filtrat liquide S10.",
    },
    {
        "Équipement": "SEP-2 & REC-1",
        "Section": "A — Répartition & recyclage",
        "Conditions": "65 °C, Wegstein (< 1e-6)",
        "Entrées": "S10",
        "Sorties": "S11 (produit 28 %), S12 = S13 (recyclage)",
        "Rôle détaillé": "Divise le filtrat entre l'acide produit S11 dirigé vers la Section B et la boucle REC-1 retournant vers MIX-1 pour contrôler le taux de solides.",
    },
]

equipements_b = [
    {
        "Équipement": "HX-1 (optionnel)",
        "Section": "B — Préchauffage",
        "Conditions": "Condensats H-1 : 118 → 80 °C",
        "Entrées": "S14 (S11 / 4 à 50 °C)",
        "Sorties": "S15",
        "Rôle détaillé": "Préchauffe l'acide faible S14 par récupération thermique sur les condensats de H-1 afin de réduire la consommation de vapeur vive.",
    },
    {
        "Équipement": "MIX-3",
        "Section": "B — Boucle de circulation",
        "Conditions": "~85 °C, 1.101 bar",
        "Entrées": "S15, S21 (boucle chaude)",
        "Sorties": "S16",
        "Rôle détaillé": "Mélange l'alimentation diluée S15 avec le débit massif de circulation S21 (13 133 t/h par échelon) pour limiter l'encrassement.",
    },
    {
        "Équipement": "EV-1",
        "Section": "B — Évaporation sous vide",
        "Conditions": "83 °C, 0.101 bar",
        "Entrées": "S16",
        "Sorties": "S17 (vapeur), liquide concentré",
        "Rôle détaillé": "Évapore sous vide 77.3 % de l'eau de S14 (calcul CoolProp) pour concentrer l'acide de ~28 % à ~52.5 % P₂O₅.",
    },
    {
        "Équipement": "Splitter",
        "Section": "B — Soutirage produit",
        "Conditions": "83 °C, 0.101 bar",
        "Entrées": "Liquide EV-1",
        "Sorties": "S19 (produit 52.5 %), S18 (boucle)",
        "Rôle détaillé": "Soutire le débit net d'acide phosphorique concentré S19 et renvoie l'excédent vers la pompe de circulation P-1.",
    },
    {
        "Équipement": "P-1",
        "Section": "B — Pompage",
        "Conditions": "ΔP = 1.0 bar, η = 75 %",
        "Entrées": "S18",
        "Sorties": "S20",
        "Rôle détaillé": "Compense les pertes de charge du circuit de circulation et assure le passage dans l'échangeur H-1.",
    },
    {
        "Équipement": "H-1",
        "Section": "B — Réchauffeur vapeur",
        "Conditions": "Vapeur 3 bar (133.5 °C), sortie S21 à 85.1 °C",
        "Entrées": "S20, vapeur 3 bar",
        "Sorties": "S21, condensats (118 °C)",
        "Rôle détaillé": "Apporte la chaleur nécessaire à l'évaporation dans EV-1 en réchauffant la boucle jusqu'à 85.1 °C (boucle S21 résolue par Wegstein).",
    },
    {
        "Équipement": "C-1",
        "Section": "B — Condensation sous vide",
        "Conditions": "0.101 bar → 40 °C, eau de mer ΔT = 10 K",
        "Entrées": "S17 (vapeur EV-1), eau de mer",
        "Sorties": "S_cond_C1",
        "Rôle détaillé": "Assure le maintien du vide dans EV-1 en condensant totalement la vapeur S17 à 40 °C par refroidissement à l'eau de mer.",
    },
]

st.markdown("**Section A — Attaque, cristallisation du gypse et filtration**")
st.dataframe(pd.DataFrame(equipements_a), width="stretch", hide_index=True)

st.markdown("**Section B — Concentration sous vide (1 échelon sur 4 en parallèle)**")
st.dataframe(pd.DataFrame(equipements_b), width="stretch", hide_index=True)

st.subheader("5. Repères chiffrés issus de la simulation courante")
m1, m2, m3, m4 = st.columns(4)
m1.metric("Gypse produit (S4)", f"{res_a.indicateurs['gypse_forme_th']:.2f} t/h")
m2.metric("CO₂ dégagé (S6)", f"{res_a.flux['S6'].debits_th()['CO2']:.2f} t/h")
m3.metric(
    "Acide 28 % (S11)",
    f"{res_a.indicateurs['acide_28_th']:.2f} t/h",
    f"{res_a.indicateurs['teneur_p2o5_s11_pct']:.2f} % P₂O₅",
)
m4.metric(
    "Acide 52.5 % (4 échelons)",
    f"{res_b.indicateurs['acide_52_5_total_th']:.2f} t/h",
    f"{res_b.indicateurs['teneur_p2o5_s19_pct']:.2f} % P₂O₅",
)

st.subheader("6. Schéma complet du procédé (Sections A et B)")
fig_schema = tracer_schema_flowsheet(res_a, res_b, activer_hx1)
st.pyplot(fig_schema, width="stretch")
plt.close(fig_schema)

st.divider()
col_nav1, col_nav2, col_nav3 = st.columns(3)
with col_nav1:
    if st.button("← Retour à l'accueil", key="btn_abstract_retour_bas", width="stretch"):
        naviguer_vers("accueil")
with col_nav2:
    if st.button("Ouvrir Flowsheet A →", key="btn_abstract_fs_a", width="stretch"):
        naviguer_vers("flowsheet_a")
with col_nav3:
    if st.button("Ouvrir Flowsheet B →", key="btn_abstract_fs_b", width="stretch"):
        naviguer_vers("flowsheet_b")
