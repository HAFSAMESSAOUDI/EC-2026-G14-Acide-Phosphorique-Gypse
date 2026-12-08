"""
Interface Streamlit interactive pour la simulation et la validation du bilan
matière et énergie d'une unité d'acide phosphorique (procédé dihydrate, base PMP).

Lancement : streamlit run GUI/app.py
"""

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1] / "Python"))

from dataclasses import replace
from io import BytesIO
import os
from typing import Dict, List, Tuple

import matplotlib.patches as patches
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st

from data import (
    FRAC_FC1_S6_DEFAUT,
    FRAC_SEP1_GATEAU_DEFAUT,
    FRAC_SEP2_PRODUIT_DEFAUT,
    ParametresSectionA,
    ParametresSectionB,
    ParametresSolveur,
    SENSIBILITE_CONFIG,
)
from flowsheet_A import ResultatSectionA, executer_section_A
from flowsheet_B import ResultatSectionB, executer_section_B
from validation import construire_tableau_flux, construire_tableau_validation


PCT_CENT: float = 100.0


def _generer_excel_bytes(
    df_flux: pd.DataFrame,
    df_validation: pd.DataFrame,
    params_a: ParametresSectionA,
    params_b: ParametresSectionB,
) -> bytes:
    """Exporte les flux, la validation et les paramètres dans un classeur Excel."""
    buffer = BytesIO()
    df_params = pd.DataFrame(
        [
            {"Paramètre": "Conversion R1 (%)", "Valeur": params_a.conversion_r1 * PCT_CENT},
            {"Paramètre": "Conversion R2 (%)", "Valeur": params_a.conversion_r2 * PCT_CENT},
            {"Paramètre": "Débit H2SO4 S2 (t/h)", "Valeur": params_a.debit_h2so4_s2_th},
            {"Paramètre": "Débit eau de lavage S7 (t/h)", "Valeur": params_a.debit_eau_lavage_s7_th},
            {"Paramètre": "HX-1 activé", "Valeur": "Oui" if params_b.activer_hx1 else "Non"},
            {"Paramètre": "Nombre d'échelons Section B", "Valeur": params_b.nb_echelons},
        ]
    )
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        df_flux.to_excel(writer, sheet_name="Flux_S1_S21", index=False)
        df_validation.to_excel(writer, sheet_name="Validation", index=False)
        df_params.to_excel(writer, sheet_name="Parametres", index=False)
    buffer.seek(0)
    return buffer.getvalue()


def _dessiner_boite(
    ax: plt.Axes,
    x: float,
    y: float,
    w: float,
    h: float,
    titre: str,
    sous_titre: str,
    couleur_fond: str,
    couleur_bord: str,
    pointilles: bool = False,
) -> None:
    """Dessine un bloc équipement sur le schéma de procédé matplotlib."""
    style = "--" if pointilles else "-"
    rect = patches.FancyBboxPatch(
        (x, y),
        w,
        h,
        boxstyle="round,pad=0.12",
        facecolor=couleur_fond,
        edgecolor=couleur_bord,
        linewidth=1.8,
        linestyle=style,
    )
    ax.add_patch(rect)
    ax.text(
        x + w / 2.0,
        y + h * 0.63,
        titre,
        ha="center",
        va="center",
        fontsize=9,
        fontweight="bold",
        color="#111827",
    )
    ax.text(
        x + w / 2.0,
        y + h * 0.30,
        sous_titre,
        ha="center",
        va="center",
        fontsize=7.2,
        color="#374151",
    )


def _dessiner_fleche(
    ax: plt.Axes,
    p1: Tuple[float, float],
    p2: Tuple[float, float],
    etiquette: str = "",
    couleur: str = "#1F2937",
    decalage_texte: Tuple[float, float] = (0.0, 0.25),
) -> None:
    """Trace une flèche orientée et son étiquette de flux."""
    ax.annotate(
        "",
        xy=p2,
        xytext=p1,
        arrowprops=dict(arrowstyle="-|>", color=couleur, lw=1.4, mutation_scale=12),
    )
    if etiquette:
        mx = (p1[0] + p2[0]) / 2.0 + decalage_texte[0]
        my = (p1[1] + p2[1]) / 2.0 + decalage_texte[1]
        ax.text(
            mx,
            my,
            etiquette,
            ha="center",
            va="center",
            fontsize=7.0,
            color=couleur,
            bbox=dict(boxstyle="round,pad=0.15", facecolor="white", edgecolor="none", alpha=0.85),
        )


def _tracer_schema_flowsheet(
    res_a: ResultatSectionA,
    res_b: ResultatSectionB,
    activer_hx1: bool,
) -> plt.Figure:
    """Génère le schéma bloc complet des Sections A et B avec débits et températures."""
    fig, ax = plt.subplots(figsize=(15, 8.2))
    ax.set_xlim(0, 22)
    ax.set_ylim(0, 12)
    ax.axis("off")

    # Bandeaux de section
    ax.add_patch(
        patches.Rectangle((0.3, 6.1), 21.4, 5.5, facecolor="#F0F9FF", edgecolor="#BAE6FD", lw=1.2)
    )
    ax.text(0.6, 11.25, "SECTION A — Attaque, cristallisation gypse, flash cooler et filtration", fontsize=10.5, fontweight="bold", color="#0369A1")

    ax.add_patch(
        patches.Rectangle((0.3, 0.4), 21.4, 5.3, facecolor="#FFFBEB", edgecolor="#FDE68A", lw=1.2)
    )
    ax.text(0.6, 5.35, "SECTION B — Concentration sous vide (1 échelon sur 4)", fontsize=10.5, fontweight="bold", color="#B45309")

    fa = res_a.flux
    fb = res_b.flux

    def lbl(flux_nom: str, dico: Dict[str, object], titre_affiche: str = "") -> str:
        fl = dico[flux_nom]
        entete = titre_affiche if titre_affiche else flux_nom
        return f"{entete}\n{fl.debit_total_th():.1f} t/h | {fl.temperature_c:.1f}°C"  # type: ignore[attr-defined]

    # Blocs Section A
    _dessiner_boite(ax, 2.2, 8.0, 2.0, 1.3, "MIX-1", "Mélange attaque", "#DBEAFE", "#1D4ED8")
    _dessiner_boite(ax, 5.4, 8.0, 2.2, 1.3, "R-1", f"Attaque {fa['S4'].temperature_c:.0f}°C", "#BFDBFE", "#1D4ED8")
    _dessiner_boite(ax, 8.8, 8.0, 2.1, 1.3, "FC-1", f"Flash {fa['S5'].temperature_c:.0f}°C", "#E0E7FF", "#4338CA")
    _dessiner_boite(ax, 12.1, 8.0, 2.0, 1.3, "MIX-2", "Lavage", "#DBEAFE", "#1D4ED8")
    _dessiner_boite(ax, 15.3, 8.0, 2.1, 1.3, "SEP-1", "Filtre", "#DCFCE7", "#15803D")
    _dessiner_boite(ax, 18.6, 8.0, 2.1, 1.3, "SEP-2", "Répartition", "#DCFCE7", "#15803D")

    # Flèches Section A
    _dessiner_fleche(ax, (0.5, 9.0), (2.2, 8.9), lbl("S1", fa), decalage_texte=(-0.1, 0.45))
    _dessiner_fleche(ax, (0.5, 8.1), (2.2, 8.3), lbl("S2", fa), decalage_texte=(-0.1, -0.45))
    _dessiner_fleche(ax, (4.2, 8.65), (5.4, 8.65), lbl("S3", fa), decalage_texte=(0.0, 0.45))
    _dessiner_fleche(ax, (7.6, 8.65), (8.8, 8.65), lbl("S4", fa), decalage_texte=(0.0, 0.45))
    _dessiner_fleche(ax, (9.85, 9.3), (9.85, 10.6), lbl("S6", fa), couleur="#6366F1", decalage_texte=(1.1, 0.0))
    _dessiner_fleche(ax, (10.9, 8.65), (12.1, 8.65), lbl("S5", fa), decalage_texte=(0.0, 0.45))
    _dessiner_fleche(ax, (13.1, 10.4), (13.1, 9.3), lbl("S7", fa), decalage_texte=(1.0, 0.1))
    _dessiner_fleche(ax, (14.1, 8.65), (15.3, 8.65), lbl("S8", fa), decalage_texte=(0.0, 0.45))
    _dessiner_fleche(ax, (16.35, 9.3), (16.35, 10.6), lbl("S9", fa, "S9 (Gâteau)"), couleur="#B91C1C", decalage_texte=(1.2, 0.0))
    _dessiner_fleche(ax, (17.4, 8.65), (18.6, 8.65), lbl("S10", fa), decalage_texte=(0.0, 0.45))
    _dessiner_fleche(ax, (20.7, 8.65), (21.5, 8.65), lbl("S11", fa), couleur="#047857", decalage_texte=(-0.2, 0.55))

    # Recyclage REC-1 (S12 -> S13 -> MIX-1)
    ax.plot([19.65, 19.65, 3.2, 3.2], [8.0, 6.7, 6.7, 8.0], color="#0284C7", lw=1.6, linestyle="--")
    _dessiner_fleche(ax, (3.2, 6.8), (3.2, 8.0), "", couleur="#0284C7")
    ax.text(
        11.4,
        6.95,
        f"REC-1 : S12 = S13 = {fa['S12'].debit_total_th():.1f} t/h ({fa['S12'].temperature_c:.1f}°C)",
        ha="center",
        va="center",
        fontsize=7.6,
        fontweight="bold",
        color="#0369A1",
        bbox=dict(boxstyle="round,pad=0.2", facecolor="white", edgecolor="#BAE6FD"),
    )

    # Blocs Section B
    _dessiner_boite(
        ax,
        2.3,
        2.5,
        2.1,
        1.25,
        "HX-1",
        "Actif" if activer_hx1 else "Bypass",
        "#FEF3C7" if activer_hx1 else "#F3F4F6",
        "#D97706" if activer_hx1 else "#9CA3AF",
        pointilles=not activer_hx1,
    )
    _dessiner_boite(ax, 5.7, 2.5, 2.0, 1.25, "MIX-3", "Mélange circ.", "#FDE68A", "#B45309")
    _dessiner_boite(ax, 9.0, 2.5, 2.2, 1.25, "EV-1", f"Vide {fb['S17'].pression_bar:.3f} bar", "#FED7AA", "#C2410C")
    _dessiner_boite(ax, 13.0, 3.6, 2.2, 1.2, "C-1", f"Cond. {fb['S_cond_C1'].temperature_c:.0f}°C", "#E0F2FE", "#0284C7")
    _dessiner_boite(ax, 13.0, 1.4, 2.2, 1.2, "Splitter", "Partage boucle", "#FEF3C7", "#B45309")
    _dessiner_boite(ax, 16.5, 1.4, 1.8, 1.2, "P-1", "ΔP = 1 bar", "#E5E7EB", "#4B5563")
    _dessiner_boite(ax, 19.2, 1.4, 2.1, 1.2, "H-1", f"Vapeur {res_b.infos_h1['debit_vapeur_th']:.1f} t/h", "#FECACA", "#B91C1C")

    # Flèches Section B
    _dessiner_fleche(ax, (0.5, 3.12), (2.3, 3.12), lbl("S14", fb), decalage_texte=(-0.1, 0.45))
    _dessiner_fleche(ax, (4.4, 3.12), (5.7, 3.12), lbl("S15", fb), decalage_texte=(0.0, 0.45))
    _dessiner_fleche(ax, (7.7, 3.12), (9.0, 3.12), lbl("S16", fb), decalage_texte=(0.0, 0.45))
    _dessiner_fleche(ax, (11.2, 3.45), (13.0, 4.15), lbl("S17", fb), couleur="#0284C7", decalage_texte=(-0.1, 0.42))
    _dessiner_fleche(ax, (15.2, 4.2), (17.2, 4.2), f"Cond. {fb['S_cond_C1'].debit_total_th():.2f} t/h", couleur="#0284C7", decalage_texte=(0.0, 0.35))
    _dessiner_fleche(ax, (11.2, 2.75), (13.0, 2.05), "Liq. EV-1", decalage_texte=(-0.2, -0.38))
    _dessiner_fleche(ax, (14.1, 1.4), (14.1, 0.55), lbl("S19", fb, "S19 (Acide 52.5%)"), couleur="#047857", decalage_texte=(1.6, 0.0))
    _dessiner_fleche(ax, (15.2, 2.0), (16.5, 2.0), lbl("S18", fb), decalage_texte=(0.0, 0.45))
    _dessiner_fleche(ax, (18.3, 2.0), (19.2, 2.0), lbl("S20", fb), decalage_texte=(0.0, 0.45))

    # Boucle de retour S21 -> MIX-3
    ax.plot([20.25, 20.25, 6.7, 6.7], [1.4, 0.75, 0.75, 2.5], color="#D97706", lw=1.6, linestyle="--")
    _dessiner_fleche(ax, (6.7, 0.8), (6.7, 2.5), "", couleur="#D97706")
    ax.text(
        10.5,
        0.98,
        f"S21 : {fb['S21'].debit_total_th():.0f} t/h | {fb['S21'].temperature_c:.1f}°C",
        ha="center",
        va="center",
        fontsize=7.6,
        fontweight="bold",
        color="#B45309",
        bbox=dict(boxstyle="round,pad=0.2", facecolor="white", edgecolor="#FDE68A"),
    )

    fig.tight_layout()
    return fig


def _tracer_convergence(
    hist_a: List[Dict[str, float]],
    hist_b: List[Dict[str, float]],
) -> plt.Figure:
    """Trace l'historique de convergence Wegstein des deux boucles."""
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.2))
    donnees = [
        ("Section A — Boucle REC-1 (S13 = S12)", hist_a, "#0284C7"),
        ("Section B — Boucle de circulation (S21)", hist_b, "#D97706"),
    ]
    for ax, (titre, hist, couleur) in zip(axes, donnees):
        df_h = pd.DataFrame(hist)
        ax.semilogy(df_h["iteration"], df_h["erreur_rel"], marker="o", color=couleur, lw=2.0)
        ax.axhline(
            ParametresSolveur().tolerance_relative,
            color="#DC2626",
            linestyle="--",
            lw=1.2,
            label=f"Tolérance ({ParametresSolveur().tolerance_relative:.0e})",
        )
        ax.set_title(titre, fontsize=10, fontweight="bold")
        ax.set_xlabel("Itération")
        ax.set_ylabel("Erreur relative max")
        ax.grid(True, which="both", alpha=0.3)
        ax.legend()

    fig.tight_layout()
    return fig


def _executer_sensibilite(
    params_a_base: ParametresSectionA,
    params_b_base: ParametresSectionB,
) -> Dict[str, pd.DataFrame]:
    """Calcule les courbes de sensibilité sur R1, H2SO4 (S2) et eau de lavage (S7)."""
    solveur = ParametresSolveur()
    resultats: Dict[str, pd.DataFrame] = {}

    def evaluer_point(pa: ParametresSectionA) -> Dict[str, float]:
        ra = executer_section_A(pa, solveur)
        rb = executer_section_B(ra.flux["S11"], params_b_base, solveur)
        return {
            "p2o5_s11_pct": ra.indicateurs["teneur_p2o5_s11_pct"],
            "p2o5_s19_pct": rb.indicateurs["teneur_p2o5_s19_pct"],
            "gypse_th": ra.indicateurs["gypse_forme_th"],
            "vapeur_echelon_th": rb.indicateurs["vapeur_h1_echelon_th"],
        }

    # 1. Balayage conversion R1 (%)
    c_min, c_max, n_c = SENSIBILITE_CONFIG["conversion_r1_pct"]
    lignes_r1: List[Dict[str, float]] = []
    for val in np.linspace(c_min, c_max, n_c):
        met = evaluer_point(replace(params_a_base, conversion_r1=float(val) / PCT_CENT))
        met["parametre"] = float(val)
        lignes_r1.append(met)
    resultats["conversion_r1"] = pd.DataFrame(lignes_r1)

    # 2. Balayage débit H2SO4 S2 (t/h)
    h_min, h_max, n_h = SENSIBILITE_CONFIG["debit_h2so4_th"]
    lignes_h2so4: List[Dict[str, float]] = []
    for val in np.linspace(h_min, h_max, n_h):
        met = evaluer_point(replace(params_a_base, debit_h2so4_s2_th=float(val)))
        met["parametre"] = float(val)
        lignes_h2so4.append(met)
    resultats["debit_h2so4"] = pd.DataFrame(lignes_h2so4)

    # 3. Balayage eau de lavage S7 (t/h)
    w_min, w_max, n_w = SENSIBILITE_CONFIG["debit_eau_lavage_th"]
    lignes_eau: List[Dict[str, float]] = []
    for val in np.linspace(w_min, w_max, n_w):
        met = evaluer_point(replace(params_a_base, debit_eau_lavage_s7_th=float(val)))
        met["parametre"] = float(val)
        lignes_eau.append(met)
    resultats["debit_eau_lavage"] = pd.DataFrame(lignes_eau)

    return resultats


def _tracer_sensibilite(sens: Dict[str, pd.DataFrame]) -> plt.Figure:
    """Trace la grille 3x3 des courbes de sensibilité."""
    fig, axes = plt.subplots(3, 3, figsize=(13.5, 10.0))

    colonnes = [
        ("conversion_r1", "Conversion R1 (%)"),
        ("debit_h2so4", "Débit H2SO4 S2 (t/h)"),
        ("debit_eau_lavage", "Eau de lavage S7 (t/h)"),
    ]
    lignes = [
        ("p2o5_s11_pct", "Teneur P2O5 S11 (%)", "#0284C7", "p2o5_s19_pct", "P2O5 S19 (%)"),
        ("gypse_th", "Gypse formé S4 (t/h)", "#16A34A", None, None),
        ("vapeur_echelon_th", "Vapeur H-1 / échelon (t/h)", "#DC2626", None, None),
    ]

    for row_idx, (y_col, y_label, couleur, y_col2, y_label2) in enumerate(lignes):
        for col_idx, (cle_df, x_label) in enumerate(colonnes):
            ax = axes[row_idx, col_idx]
            df = sens[cle_df]
            ax.plot(df["parametre"], df[y_col], marker="o", markersize=4, color=couleur, lw=1.8, label=y_label)
            if y_col2 is not None and y_label2 is not None:
                ax2 = ax.twinx()
                ax2.plot(
                    df["parametre"],
                    df[y_col2],
                    marker="s",
                    markersize=3.5,
                    linestyle="--",
                    color="#D97706",
                    lw=1.5,
                    label=y_label2,
                )
                if col_idx == len(colonnes) - 1:
                    ax2.set_ylabel(y_label2, fontsize=8.5, color="#D97706")
                ax2.tick_params(axis="y", labelsize=8, colors="#D97706")
            if row_idx == len(lignes) - 1:
                ax.set_xlabel(x_label, fontsize=9)
            if col_idx == 0:
                ax.set_ylabel(y_label, fontsize=9)
            ax.grid(True, alpha=0.3)
            ax.tick_params(labelsize=8)

    fig.suptitle("Analyse de sensibilité : paramètres d'attaque/lavage vs performances", fontsize=12, fontweight="bold")
    fig.tight_layout()
    return fig


def main() -> None:
    """Point d'entrée principal de l'application Streamlit."""
    st.set_page_config(
        page_title="Acide Phosphorique (Dihydrate PMP) — Bilan M&E",
        layout="wide",
    )

    st.title("Unité d'acide phosphorique par voie humide (procédé dihydrate, base PMP)")
    st.caption(
        "Simulation des bilans matière et énergie (Sections A et B) avec propriétés vapeur CoolProp "
        "et solveur de recyclage Wegstein — outil de validation pour DWSIM."
    )

    # ---------------- Barre latérale ----------------
    with st.sidebar:
        st.header("Paramètres opératoires")

        st.subheader("Réactions & Alimentation (Section A)")
        conv_r1_pct = st.slider("Conversion R1 — Ca3(PO4)2 (%)", 75.0, 100.0, 95.0, 0.5)
        conv_r2_pct = st.slider("Conversion R2 — CaCO3 (%)", 80.0, 100.0, 100.0, 0.5)
        debit_h2so4 = st.number_input("Débit H2SO4 dans S2 (t/h)", min_value=80.0, max_value=240.0, value=164.0, step=1.0)
        debit_s7 = st.number_input("Eau de lavage S7 (t/h)", min_value=100.0, max_value=320.0, value=200.4, step=1.0)

        st.subheader("Fractions de séparation (Section A)")
        with st.expander("FC-1, SEP-1 et SEP-2", expanded=False):
            fc1_h2o = st.slider(
                "FC-1 : fraction H2O vers S6 (%)",
                5.0,
                25.0,
                FRAC_FC1_S6_DEFAUT["H2O"] * PCT_CENT,
                0.1,
            )
            sep1_h3po4 = st.slider(
                "SEP-1 : H3PO4 vers gâteau S9 (%)",
                0.5,
                10.0,
                FRAC_SEP1_GATEAU_DEFAUT["H3PO4"] * PCT_CENT,
                0.05,
            )
            sep1_h2so4 = st.slider(
                "SEP-1 : H2SO4 vers gâteau S9 (%)",
                0.5,
                10.0,
                FRAC_SEP1_GATEAU_DEFAUT["H2SO4"] * PCT_CENT,
                0.05,
            )
            sep1_h2o = st.slider(
                "SEP-1 : H2O vers gâteau S9 (%)",
                5.0,
                30.0,
                FRAC_SEP1_GATEAU_DEFAUT["H2O"] * PCT_CENT,
                0.1,
            )
            sep2_h3po4 = st.slider(
                "SEP-2 : H3PO4 vers produit S11 (%)",
                15.0,
                50.0,
                FRAC_SEP2_PRODUIT_DEFAUT["H3PO4"] * PCT_CENT,
                0.1,
            )
            sep2_h2so4 = st.slider(
                "SEP-2 : H2SO4 vers produit S11 (%)",
                15.0,
                50.0,
                FRAC_SEP2_PRODUIT_DEFAUT["H2SO4"] * PCT_CENT,
                0.1,
            )
            sep2_h2o = st.slider(
                "SEP-2 : H2O vers produit S11 (%)",
                10.0,
                45.0,
                FRAC_SEP2_PRODUIT_DEFAUT["H2O"] * PCT_CENT,
                0.1,
            )

        st.subheader("Concentration (Section B)")
        activer_hx1 = st.toggle("Activer le préchauffeur HX-1", value=False)

    # Construction des configurations
    frac_fc1 = dict(FRAC_FC1_S6_DEFAUT)
    frac_fc1["H2O"] = fc1_h2o / PCT_CENT

    frac_sep1 = dict(FRAC_SEP1_GATEAU_DEFAUT)
    frac_sep1["H3PO4"] = sep1_h3po4 / PCT_CENT
    frac_sep1["H2SO4"] = sep1_h2so4 / PCT_CENT
    frac_sep1["H2O"] = sep1_h2o / PCT_CENT

    frac_sep2 = dict(FRAC_SEP2_PRODUIT_DEFAUT)
    frac_sep2["H3PO4"] = sep2_h3po4 / PCT_CENT
    frac_sep2["H2SO4"] = sep2_h2so4 / PCT_CENT
    frac_sep2["H2O"] = sep2_h2o / PCT_CENT

    params_a = ParametresSectionA(
        conversion_r1=conv_r1_pct / PCT_CENT,
        conversion_r2=conv_r2_pct / PCT_CENT,
        debit_h2so4_s2_th=debit_h2so4,
        debit_eau_lavage_s7_th=debit_s7,
        frac_fc1_s6=frac_fc1,
        frac_sep1_gateau=frac_sep1,
        frac_sep2_produit=frac_sep2,
    )
    params_b = ParametresSectionB(activer_hx1=activer_hx1)
    solveur = ParametresSolveur()

    # Exécution des simulations
    res_a = executer_section_A(params_a, solveur)
    res_b = executer_section_B(res_a.flux["S11"], params_b, solveur)
    res_b_sans_hx1 = (
        res_b
        if not activer_hx1
        else executer_section_B(res_a.flux["S11"], replace(params_b, activer_hx1=False), solveur)
    )
    res_b_avec_hx1 = (
        res_b
        if activer_hx1
        else executer_section_B(res_a.flux["S11"], replace(params_b, activer_hx1=True), solveur)
    )

    df_flux = construire_tableau_flux(res_a, res_b)
    df_validation = construire_tableau_validation(
        res_a=res_a,
        res_b_sans_hx1=res_b_sans_hx1,
        res_b_avec_hx1=res_b_avec_hx1,
    )

    # Bandeau métriques synthétiques
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Gypse formé (S4)", f"{res_a.indicateurs['gypse_forme_th']:.2f} t/h")
    c2.metric(
        "Acide 28 % P2O5 (S11)",
        f"{res_a.indicateurs['acide_28_th']:.2f} t/h",
        f"{res_a.indicateurs['teneur_p2o5_s11_pct']:.2f} % P2O5",
    )
    c3.metric(
        "Acide 52.5 % (4 échelons)",
        f"{res_b.indicateurs['acide_52_5_total_th']:.2f} t/h",
        f"{res_b.indicateurs['teneur_p2o5_s19_pct']:.2f} % P2O5",
    )
    c4.metric(
        "Vapeur H-1 / échelon",
        f"{res_b.indicateurs['vapeur_h1_echelon_th']:.2f} t/h",
        f"{res_b.indicateurs['q_h1_mw']:.2f} MW",
    )
    c5.metric(
        "Pertes P2O5 gâteau S9",
        f"{res_a.indicateurs['p2o5_total_perdu_gateau_th']:.2f} t/h",
        f"Rdt P2O5 {res_a.indicateurs['rendement_p2o5_pct']:.1f} %",
    )

    # Export Excel dans la barre latérale
    with st.sidebar:
        st.divider()
        excel_bytes = _generer_excel_bytes(df_flux, df_validation, params_a, params_b)
        st.download_button(
            label="Exporter le bilan Excel (.xlsx)",
            data=excel_bytes,
            file_name="bilan_acide_phosphorique_PMP.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            width="stretch",
        )

    # Onglets applicatifs
    tab_flux, tab_schema, tab_val, tab_conv, tab_sens = st.tabs(
        [
            "Flux (S1 à S21)",
            "Schéma du flowsheet",
            "Validation",
            "Convergence du recyclage",
            "Analyse de sensibilité",
        ]
    )

    with tab_flux:
        st.subheader("Tableau complet des flux (t/h, °C, bar)")
        st.dataframe(df_flux, width="stretch", hide_index=True)

        col_e1, col_e2 = st.columns(2)
        with col_e1:
            st.markdown("**Bilan énergétique Section A**")
            st.write(
                f"- Réacteur R-1 : **Q_rxn = {res_a.infos_reacteur['q_rxn_mw']:.2f} MW** "
                f"(ΔHr1 = {res_a.infos_reacteur['dhr1_kj_mol']:.1f} kJ/mol, "
                f"ΔHr2 = {res_a.infos_reacteur['dhr2_kj_mol']:.1f} kJ/mol)"
            )
            st.write(
                f"- Bilan global Section A : entrées **{res_a.indicateurs['entrees_totales_th']:.2f} t/h** "
                f"| sorties **{res_a.indicateurs['sorties_totales_th']:.2f} t/h** "
                f"(écart {res_a.indicateurs['ecart_bilan_global_th']:.4f} t/h)"
            )
            st.write(
                f"- Pertes P2O5 gâteau S9 : **{res_a.indicateurs['p2o5_soluble_gateau_th']:.2f} t/h** soluble "
                f"+ **{res_a.indicateurs['p2o5_inattaque_gateau_th']:.2f} t/h** inattaqué "
                f"= **{res_a.indicateurs['p2o5_total_perdu_gateau_th']:.2f} t/h**"
            )

        with col_e2:
            st.markdown("**Bilan énergétique Section B (1 échelon / 4)**")
            st.write(
                f"- HX-1 ({'activé' if activer_hx1 else 'désactivé'}) : "
                f"**Q_HX1 = {res_b.indicateurs['q_hx1_mw']:.2f} MW**, "
                f"S15 à **{res_b.indicateurs['t_s15_c']:.2f} °C**"
            )
            st.write(
                f"- Réchauffeur H-1 : **Q_H1 = {res_b.indicateurs['q_h1_mw']:.2f} MW**, "
                f"vapeur 3 bar = **{res_b.indicateurs['vapeur_h1_echelon_th']:.2f} t/h** "
                f"({res_b.indicateurs['vapeur_h1_total_th']:.2f} t/h sur 4 échelons)"
            )
            st.write(
                f"- Condenseur C-1 (0.101 bar -> 40 °C) : **Q_C1 = {res_b.indicateurs['q_c1_mw']:.2f} MW**, "
                f"eau de mer (ΔT=10 K) = **{res_b.indicateurs['eau_mer_c1_th']:.0f} t/h**, "
                f"pompe P-1 = **{res_b.indicateurs['w_p1_mw']:.3f} MW**"
            )

    with tab_schema:
        st.subheader("Schéma du procédé (Sections A et B)")
        fig_schema = _tracer_schema_flowsheet(res_a, res_b, activer_hx1)
        st.pyplot(fig_schema, width="stretch")
        plt.close(fig_schema)

    with tab_val:
        st.subheader("Tableau de validation contre valeurs attendues et repères PMP")
        st.dataframe(df_validation, width="stretch", hide_index=True)
        st.info(
            "Les valeurs attendues proviennent d'un bilan calculé à la main avec hypothèses simplifiées "
            "(ni issues de DWSIM ni de mesures usine). Les écarts éventuels (> 1 %) ne sont jamais forcés "
            "et sont explicités dans la colonne d'explication."
        )

    with tab_conv:
        st.subheader("Historique de convergence Wegstein (tolérance relative 1e-6)")
        fig_conv = _tracer_convergence(
            res_a.historique_convergence, res_b.historique_convergence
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

    with tab_sens:
        st.subheader("Analyse de sensibilité paramétrique")
        st.write(
            "Impact de la conversion R1, du débit d'acide sulfurique (S2) et du débit d'eau de lavage (S7) "
            "sur la teneur en P2O5 (S11 et S19), la formation de gypse et la consommation de vapeur H-1."
        )
        sens = _executer_sensibilite(params_a, params_b)
        fig_sens = _tracer_sensibilite(sens)
        st.pyplot(fig_sens, width="stretch")
        plt.close(fig_sens)


if __name__ == "__main__":
    if st.runtime.exists():
        main()
    else:
        from streamlit.web import cli as stcli

        sys.argv = ["streamlit", "run", os.path.abspath(__file__), *sys.argv[1:]]
        sys.exit(stcli.main())
