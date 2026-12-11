"""
Fonctions partagées de simulation, bilans énergétiques GUI, composants HTML
PMP SimPro, graphiques DWSIM/dark-mode et export Excel pour l'interface multipage.
"""

import sys
from pathlib import Path

_PYTHON_DIR = str(Path(__file__).resolve().parents[1] / "Python")
if _PYTHON_DIR not in sys.path:
    sys.path.append(_PYTHON_DIR)

import base64
import html
from dataclasses import replace
from io import BytesIO
from typing import Any, Dict, List, Sequence, Tuple

import matplotlib.patches as patches
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st

from blocks import (
    Flux,
    enthalpie_eau_liquide_kj_kg,
    enthalpie_vapeur_eau_kj_kg,
)
from data import (
    COMPOSES,
    FRAC_FC1_S6_DEFAUT,
    FRAC_SEP1_GATEAU_DEFAUT,
    FRAC_SEP2_PRODUIT_DEFAUT,
    KW_PAR_MW,
    P_ATM_BAR,
    ParametresSectionA,
    ParametresSectionB,
    ParametresSolveur,
    SECONDES_PAR_HEURE,
)
from flowsheet_A import ResultatSectionA, executer_section_A
from flowsheet_B import ResultatSectionB, executer_section_B
from validation import construire_tableau_flux, construire_tableau_validation


PCT_CENT: float = 100.0
T_REF_C_GUI: float = 25.0
GUI_DIR: Path = Path(__file__).resolve().parent
ASSETS_DIR: Path = GUI_DIR / "assets"

# Capacités thermiques massiques moyennes à 25-80 °C (kJ/(kg·K), NIST/JANAF)
CP_COMPOSES_GUI: Dict[str, float] = {
    "H2O": 4.186,
    "H2SO4": 1.416,
    "H3PO4": 1.480,
    "CO2": 0.843,
    "Ca3(PO4)2": 0.734,
    "CaCO3": 0.834,
    "CaSO4·2H2O": 1.080,
    "SiO2": 0.739,
}

PAGES_NAV: List[Tuple[str, str]] = [
    ("accueil", "Accueil"),
    ("tableau_de_bord", "Flux (S1–S21)"),
    ("flowsheet_a", "Flowsheet A"),
    ("flowsheet_b", "Flowsheet B"),
    ("validation", "Validation PMP"),
    ("convergence", "Convergence"),
    ("export_a_propos", "Export & À propos"),
]


# ---------------------------------------------------------------------------
# Utilitaires énergétiques locaux (calculés sur les sorties de Python/)
# ---------------------------------------------------------------------------


def _capacite_flux_kw_k(flux: Flux) -> float:
    """Capacité calorifique du courant (ṁ·Cp) en kW/K."""
    return float(
        sum(flux.debits_kgh[c] * CP_COMPOSES_GUI.get(c, 0.0) for c in COMPOSES)
        / SECONDES_PAR_HEURE
    )


def _enthalpie_sensible_kw(flux: Flux) -> float:
    """Enthalpie sensible du courant par rapport à 25 °C en kW."""
    return _capacite_flux_kw_k(flux) * (flux.temperature_c - T_REF_C_GUI)


def _bilan_melangeur_gui(
    entrees: Sequence[Flux],
    sortie: Flux,
    cp_par_flux: Sequence[float] | None = None,
    cp_sortie: float | None = None,
) -> Dict[str, float]:
    """Calcule la capacité thermique et le bilan enthalpique d'un mélangeur."""
    if cp_par_flux is not None:
        h_in = sum(
            (f.debit_total_kgh() * cp / SECONDES_PAR_HEURE) * (f.temperature_c - T_REF_C_GUI)
            for f, cp in zip(entrees, cp_par_flux)
        )
    else:
        h_in = sum(_enthalpie_sensible_kw(f) for f in entrees)

    if cp_sortie is not None:
        m_cp_out = (sortie.debit_total_kgh() * cp_sortie) / SECONDES_PAR_HEURE
        h_out = m_cp_out * (sortie.temperature_c - T_REF_C_GUI)
    else:
        m_cp_out = _capacite_flux_kw_k(sortie)
        h_out = _enthalpie_sensible_kw(sortie)

    q_kw = h_out - h_in
    return {
        "q_kw": q_kw,
        "q_mw": q_kw / KW_PAR_MW,
        "h_entree_kw": h_in,
        "h_sortie_kw": h_out,
        "m_cp_sortie_kw_k": m_cp_out,
    }


def _bilan_separateur_gui(
    entree: Flux,
    tete: Flux,
    pied: Flux,
    vaporiser_h2o_tete: bool = False,
) -> Dict[str, float]:
    """Calcule le bilan énergétique d'un séparateur (sensible + latente éventuelle)."""
    h_in = _enthalpie_sensible_kw(entree)
    h_tete_sens = _enthalpie_sensible_kw(tete)
    h_pied_sens = _enthalpie_sensible_kw(pied)
    q_sens = (h_tete_sens + h_pied_sens) - h_in
    q_lat = 0.0
    if vaporiser_h2o_tete and tete.debits_kgh["H2O"] > 0.0:
        h_vap = enthalpie_vapeur_eau_kj_kg(tete.temperature_c, tete.pression_bar)
        h_liq = enthalpie_eau_liquide_kj_kg(tete.temperature_c, P_ATM_BAR)
        q_lat = (tete.debits_kgh["H2O"] * max(0.0, h_vap - h_liq)) / SECONDES_PAR_HEURE
    q_tot = q_sens + q_lat
    return {
        "q_sensible_kw": q_sens,
        "q_sensible_mw": q_sens / KW_PAR_MW,
        "q_latente_vap_kw": q_lat,
        "q_latente_vap_mw": q_lat / KW_PAR_MW,
        "q_total_kw": q_tot,
        "q_total_mw": q_tot / KW_PAR_MW,
        "h_entree_kw": h_in,
        "h_tete_kw": h_tete_sens + q_lat,
        "h_pied_kw": h_pied_sens,
        "m_cp_sortie_tot_kw_k": _capacite_flux_kw_k(tete) + _capacite_flux_kw_k(pied),
    }


def calculer_bilans_energie(
    res_a: ResultatSectionA,
    res_b: ResultatSectionB,
    params_b: ParametresSectionB,
) -> Tuple[Dict[str, Dict[str, float]], Dict[str, Dict[str, float]]]:
    """Calcule les bilans énergétiques détaillés par bloc pour les Sections A et B."""
    fa = res_a.flux
    fb = res_b.flux

    h_s3 = _enthalpie_sensible_kw(fa["S3"])
    h_s4 = _enthalpie_sensible_kw(fa["S4"])
    dh_sens_r1 = h_s4 - h_s3
    q_rxn_kw = float(res_a.infos_reacteur["q_rxn_kw"])
    q_tot_r1_kw = q_rxn_kw + dh_sens_r1

    ea: Dict[str, Dict[str, float]] = {
        "MIX-1": _bilan_melangeur_gui([fa["S1"], fa["S2"], fa["S13"]], fa["S3"]),
        "R-1": {
            "q_rxn_kw": q_rxn_kw,
            "q_rxn_mw": float(res_a.infos_reacteur["q_rxn_mw"]),
            "dh_sensible_kw": dh_sens_r1,
            "q_total_kw": q_tot_r1_kw,
            "q_total_mw": q_tot_r1_kw / KW_PAR_MW,
            "h_entree_kw": h_s3,
            "h_sortie_kw": h_s4,
            "m_cp_sortie_kw_k": _capacite_flux_kw_k(fa["S4"]),
        },
        "FC-1": _bilan_separateur_gui(fa["S4"], fa["S6"], fa["S5"], vaporiser_h2o_tete=True),
        "MIX-2": _bilan_melangeur_gui([fa["S5"], fa["S7"]], fa["S8"]),
        "SEP-1": _bilan_separateur_gui(fa["S8"], fa["S9"], fa["S10"], vaporiser_h2o_tete=False),
        "SEP-2": _bilan_separateur_gui(fa["S10"], fa["S11"], fa["S12"], vaporiser_h2o_tete=False),
    }

    def _m_cp_b(fl: Flux, cp_val: float) -> float:
        return (fl.debit_total_kgh() * cp_val) / SECONDES_PAR_HEURE

    def _h_sens_b(fl: Flux, cp_val: float) -> float:
        return _m_cp_b(fl, cp_val) * (fl.temperature_c - T_REF_C_GUI)

    cp_dil = params_b.cp_acide_dilue_kj_kgk
    cp_conc = params_b.cp_acide_conc_kj_kgk
    m16 = fb["S16"].debit_total_kgh()
    cp_s16 = (
        (fb["S15"].debit_total_kgh() * cp_dil + fb["S21"].debit_total_kgh() * cp_conc) / m16
        if m16 > 0.0
        else cp_conc
    )

    eb: Dict[str, Dict[str, float]] = {
        "HX-1": {
            "q_kw": float(res_b.infos_hx1["q_hx1_kw"]),
            "q_mw": float(res_b.infos_hx1["q_hx1_mw"]),
            "h_sortie_kw": _h_sens_b(fb["S15"], cp_dil),
            "m_cp_sortie_kw_k": _m_cp_b(fb["S15"], cp_dil),
        },
        "MIX-3": _bilan_melangeur_gui(
            [fb["S15"], fb["S21"]],
            fb["S16"],
            cp_par_flux=[cp_dil, cp_conc],
            cp_sortie=cp_s16,
        ),
        "EV-1": {
            "q_evap_kw": float(res_b.infos_ev1["q_evap_kw"]),
            "q_evap_mw": float(res_b.infos_ev1["q_evap_mw"]),
            "h_liq_sortie_kw": _h_sens_b(fb["S18"], cp_conc) + _h_sens_b(fb["S19"], cp_conc),
            "m_cp_sortie_tot_kw_k": (
                _m_cp_b(fb["S18"], cp_conc)
                + _m_cp_b(fb["S19"], cp_conc)
                + _capacite_flux_kw_k(fb["S17"])
            ),
        },
        "Splitter": {
            "q_kw": 0.0,
            "q_mw": 0.0,
            "h_sortie_kw": _h_sens_b(fb["S18"], cp_conc) + _h_sens_b(fb["S19"], cp_conc),
            "m_cp_s18_kw_k": _m_cp_b(fb["S18"], cp_conc),
            "m_cp_s19_kw_k": _m_cp_b(fb["S19"], cp_conc),
        },
        "H-1": {
            "q_kw": float(res_b.infos_h1["q_h1_kw"]),
            "q_mw": float(res_b.infos_h1["q_h1_mw"]),
            "h_sortie_kw": _h_sens_b(fb["S21"], cp_conc),
            "m_cp_sortie_kw_k": _m_cp_b(fb["S21"], cp_conc),
        },
        "C-1": {
            "q_kw": -float(res_b.infos_c1["q_c1_kw"]),
            "q_mw": -float(res_b.infos_c1["q_c1_mw"]),
            "h_sortie_kw": (
                fb["S_cond_C1"].debit_total_kgh() * float(res_b.infos_c1["h_liq_sortie_kj_kg"])
            )
            / SECONDES_PAR_HEURE,
            "m_cp_sortie_kw_k": _capacite_flux_kw_k(fb["S_cond_C1"]),
        },
    }
    return ea, eb


def construire_tableau_energie_gui(
    res_a: ResultatSectionA,
    res_b: ResultatSectionB,
    ea: Dict[str, Dict[str, float]],
    eb: Dict[str, Dict[str, float]],
    nb_echelons: int = 4,
) -> pd.DataFrame:
    """Construit le tableau des capacités énergétiques par bloc (E1–E8)."""
    fa = res_a.flux
    fb = res_b.flux
    lignes: List[Dict[str, object]] = [
        {
            "Section": "A",
            "Bloc": "MIX-1",
            "Équivalent DWSIM": "MIX-1",
            "Courant énergie": "— (adiabatique)",
            "Flux sortie": "S3",
            "T sortie (°C)": round(fa["S3"].temperature_c, 2),
            "Débit sortie (t/h)": round(fa["S3"].debit_total_th(), 2),
            "Capacité ṁ·Cp (kW/K)": round(ea["MIX-1"]["m_cp_sortie_kw_k"], 2),
            "H_sens sortie (kW)": round(ea["MIX-1"]["h_sortie_kw"], 2),
            "Puissance bloc Q (kW)": round(ea["MIX-1"]["q_kw"], 2),
            "Puissance bloc Q (MW)": round(ea["MIX-1"]["q_mw"], 3),
            "Commentaire": "Mélange adiabatique S1+S2+S13",
        },
        {
            "Section": "A",
            "Bloc": "R-1",
            "Équivalent DWSIM": "RCONV-1",
            "Courant énergie": "E1",
            "Flux sortie": "S4",
            "T sortie (°C)": round(fa["S4"].temperature_c, 2),
            "Débit sortie (t/h)": round(fa["S4"].debit_total_th(), 2),
            "Capacité ṁ·Cp (kW/K)": round(ea["R-1"]["m_cp_sortie_kw_k"], 2),
            "H_sens sortie (kW)": round(ea["R-1"]["h_sortie_kw"], 2),
            "Puissance bloc Q (kW)": round(ea["R-1"]["q_total_kw"], 2),
            "Puissance bloc Q (MW)": round(ea["R-1"]["q_total_mw"], 3),
            "Commentaire": (
                f"Q_rxn = {ea['R-1']['q_rxn_kw']:.1f} kW ; "
                f"ΔH_sens = {ea['R-1']['dh_sensible_kw']:+.1f} kW"
            ),
        },
        {
            "Section": "A",
            "Bloc": "FC-1",
            "Équivalent DWSIM": "CS-1",
            "Courant énergie": "E2",
            "Flux sortie": "S5 / S6",
            "T sortie (°C)": round(fa["S5"].temperature_c, 2),
            "Débit sortie (t/h)": round(fa["S5"].debit_total_th() + fa["S6"].debit_total_th(), 2),
            "Capacité ṁ·Cp (kW/K)": round(ea["FC-1"]["m_cp_sortie_tot_kw_k"], 2),
            "H_sens sortie (kW)": round(
                _enthalpie_sensible_kw(fa["S5"]) + _enthalpie_sensible_kw(fa["S6"]), 2
            ),
            "Puissance bloc Q (kW)": round(ea["FC-1"]["q_sensible_kw"], 2),
            "Puissance bloc Q (MW)": round(ea["FC-1"]["q_sensible_mw"], 3),
            "Commentaire": (
                f"Sensible 78→75 °C = {ea['FC-1']['q_sensible_kw']:.1f} kW ; "
                f"latente flash S6 = +{ea['FC-1']['q_latente_vap_kw']:.1f} kW"
            ),
        },
        {
            "Section": "A",
            "Bloc": "MIX-2",
            "Équivalent DWSIM": "MIX-3",
            "Courant énergie": "— (adiabatique)",
            "Flux sortie": "S8",
            "T sortie (°C)": round(fa["S8"].temperature_c, 2),
            "Débit sortie (t/h)": round(fa["S8"].debit_total_th(), 2),
            "Capacité ṁ·Cp (kW/K)": round(ea["MIX-2"]["m_cp_sortie_kw_k"], 2),
            "H_sens sortie (kW)": round(ea["MIX-2"]["h_sortie_kw"], 2),
            "Puissance bloc Q (kW)": round(ea["MIX-2"]["q_kw"], 2),
            "Puissance bloc Q (MW)": round(ea["MIX-2"]["q_mw"], 3),
            "Commentaire": "Mélange adiabatique S5+S7",
        },
        {
            "Section": "A",
            "Bloc": "SEP-1",
            "Équivalent DWSIM": "CS-2",
            "Courant énergie": "E4",
            "Flux sortie": "S9 / S10",
            "T sortie (°C)": round(fa["S10"].temperature_c, 2),
            "Débit sortie (t/h)": round(fa["S9"].debit_total_th() + fa["S10"].debit_total_th(), 2),
            "Capacité ṁ·Cp (kW/K)": round(ea["SEP-1"]["m_cp_sortie_tot_kw_k"], 2),
            "H_sens sortie (kW)": round(ea["SEP-1"]["h_tete_kw"] + ea["SEP-1"]["h_pied_kw"], 2),
            "Puissance bloc Q (kW)": round(ea["SEP-1"]["q_sensible_kw"], 2),
            "Puissance bloc Q (MW)": round(ea["SEP-1"]["q_sensible_mw"], 3),
            "Commentaire": f"Refroidissement filtration {fa['S8'].temperature_c:.1f}→65.0 °C",
        },
        {
            "Section": "A",
            "Bloc": "SEP-2",
            "Équivalent DWSIM": "CS-3",
            "Courant énergie": "E5",
            "Flux sortie": "S11 / S12",
            "T sortie (°C)": round(fa["S11"].temperature_c, 2),
            "Débit sortie (t/h)": round(fa["S11"].debit_total_th() + fa["S12"].debit_total_th(), 2),
            "Capacité ṁ·Cp (kW/K)": round(ea["SEP-2"]["m_cp_sortie_tot_kw_k"], 2),
            "H_sens sortie (kW)": round(ea["SEP-2"]["h_tete_kw"] + ea["SEP-2"]["h_pied_kw"], 2),
            "Puissance bloc Q (kW)": round(ea["SEP-2"]["q_sensible_kw"], 2),
            "Puissance bloc Q (MW)": round(ea["SEP-2"]["q_sensible_mw"], 3),
            "Commentaire": "Séparation isotherme à 65.0 °C",
        },
        {
            "Section": "B (1 éch.)",
            "Bloc": "HX-1",
            "Équivalent DWSIM": "HX-1",
            "Courant énergie": "E_HX1",
            "Flux sortie": "S15",
            "T sortie (°C)": round(fb["S15"].temperature_c, 2),
            "Débit sortie (t/h)": round(fb["S15"].debit_total_th(), 2),
            "Capacité ṁ·Cp (kW/K)": round(eb["HX-1"]["m_cp_sortie_kw_k"], 2),
            "H_sens sortie (kW)": round(eb["HX-1"]["h_sortie_kw"], 2),
            "Puissance bloc Q (kW)": round(eb["HX-1"]["q_kw"], 2),
            "Puissance bloc Q (MW)": round(eb["HX-1"]["q_mw"], 3),
            "Commentaire": f"Total {nb_echelons} éch. = {eb['HX-1']['q_kw'] * nb_echelons:.1f} kW",
        },
        {
            "Section": "B (1 éch.)",
            "Bloc": "MIX-3",
            "Équivalent DWSIM": "MIX-4",
            "Courant énergie": "— (adiabatique)",
            "Flux sortie": "S16",
            "T sortie (°C)": round(fb["S16"].temperature_c, 2),
            "Débit sortie (t/h)": round(fb["S16"].debit_total_th(), 2),
            "Capacité ṁ·Cp (kW/K)": round(eb["MIX-3"]["m_cp_sortie_kw_k"], 2),
            "H_sens sortie (kW)": round(eb["MIX-3"]["h_sortie_kw"], 2),
            "Puissance bloc Q (kW)": round(eb["MIX-3"]["q_kw"], 2),
            "Puissance bloc Q (MW)": round(eb["MIX-3"]["q_mw"], 3),
            "Commentaire": "Mélange adiabatique S15+S21",
        },
        {
            "Section": "B (1 éch.)",
            "Bloc": "EV-1",
            "Équivalent DWSIM": "CS-4",
            "Courant énergie": "E6",
            "Flux sortie": "S17 / Liq",
            "T sortie (°C)": round(fb["S17"].temperature_c, 2),
            "Débit sortie (t/h)": round(
                fb["S17"].debit_total_th() + fb["S18"].debit_total_th() + fb["S19"].debit_total_th(),
                2,
            ),
            "Capacité ṁ·Cp (kW/K)": round(eb["EV-1"]["m_cp_sortie_tot_kw_k"], 2),
            "H_sens sortie (kW)": round(eb["EV-1"]["h_liq_sortie_kw"], 2),
            "Puissance bloc Q (kW)": round(eb["EV-1"]["q_evap_kw"], 2),
            "Puissance bloc Q (MW)": round(eb["EV-1"]["q_evap_mw"], 3),
            "Commentaire": (
                f"Chaleur d'évap. interne (adiabatique net) ; 4 éch. = {eb['EV-1']['q_evap_kw'] * nb_echelons:.1f} kW"
            ),
        },
        {
            "Section": "B (1 éch.)",
            "Bloc": "Splitter",
            "Équivalent DWSIM": "SPL-1",
            "Courant énergie": "— (diviseur)",
            "Flux sortie": "S18 / S19",
            "T sortie (°C)": round(fb["S19"].temperature_c, 2),
            "Débit sortie (t/h)": round(fb["S18"].debit_total_th() + fb["S19"].debit_total_th(), 2),
            "Capacité ṁ·Cp (kW/K)": round(
                eb["Splitter"]["m_cp_s18_kw_k"] + eb["Splitter"]["m_cp_s19_kw_k"], 2
            ),
            "H_sens sortie (kW)": round(eb["Splitter"]["h_sortie_kw"], 2),
            "Puissance bloc Q (kW)": 0.0,
            "Puissance bloc Q (MW)": 0.0,
            "Commentaire": f"Produit S19 = {fb['S19'].debit_total_th():.2f} t/h",
        },
        {
            "Section": "B (1 éch.)",
            "Bloc": "H-1",
            "Équivalent DWSIM": "HT-1",
            "Courant énergie": "E7",
            "Flux sortie": "S21",
            "T sortie (°C)": round(fb["S21"].temperature_c, 2),
            "Débit sortie (t/h)": round(fb["S21"].debit_total_th(), 2),
            "Capacité ṁ·Cp (kW/K)": round(eb["H-1"]["m_cp_sortie_kw_k"], 2),
            "H_sens sortie (kW)": round(eb["H-1"]["h_sortie_kw"], 2),
            "Puissance bloc Q (kW)": round(eb["H-1"]["q_kw"], 2),
            "Puissance bloc Q (MW)": round(eb["H-1"]["q_mw"], 3),
            "Commentaire": f"Chauffage 85.1 °C ; 4 éch. = {eb['H-1']['q_kw'] * nb_echelons:.1f} kW",
        },
        {
            "Section": "B (1 éch.)",
            "Bloc": "C-1",
            "Équivalent DWSIM": "CL-2",
            "Courant énergie": "E8",
            "Flux sortie": "S_cond_C1",
            "T sortie (°C)": round(fb["S_cond_C1"].temperature_c, 2),
            "Débit sortie (t/h)": round(fb["S_cond_C1"].debit_total_th(), 2),
            "Capacité ṁ·Cp (kW/K)": round(eb["C-1"]["m_cp_sortie_kw_k"], 2),
            "H_sens sortie (kW)": round(eb["C-1"]["h_sortie_kw"], 2),
            "Puissance bloc Q (kW)": round(eb["C-1"]["q_kw"], 2),
            "Puissance bloc Q (MW)": round(eb["C-1"]["q_mw"], 3),
            "Commentaire": f"Condensation 40 °C ; 4 éch. = {eb['C-1']['q_kw'] * nb_echelons:.1f} kW",
        },
    ]
    return pd.DataFrame(lignes)


# ---------------------------------------------------------------------------
# État de session et exécution de simulation
# ---------------------------------------------------------------------------


def parametres_defaut_dict() -> Dict[str, Any]:
    """Retourne le dictionnaire des paramètres opératoires nominaux."""
    return {
        "conv_r1_pct": 95.0,
        "conv_r2_pct": 100.0,
        "debit_h2so4": 164.0,
        "debit_s7": 200.4,
        "fc1_h2o": FRAC_FC1_S6_DEFAUT["H2O"] * PCT_CENT,
        "sep1_h3po4": FRAC_SEP1_GATEAU_DEFAUT["H3PO4"] * PCT_CENT,
        "sep1_h2so4": FRAC_SEP1_GATEAU_DEFAUT["H2SO4"] * PCT_CENT,
        "sep1_h2o": FRAC_SEP1_GATEAU_DEFAUT["H2O"] * PCT_CENT,
        "sep2_h3po4": FRAC_SEP2_PRODUIT_DEFAUT["H3PO4"] * PCT_CENT,
        "sep2_h2so4": FRAC_SEP2_PRODUIT_DEFAUT["H2SO4"] * PCT_CENT,
        "sep2_h2o": FRAC_SEP2_PRODUIT_DEFAUT["H2O"] * PCT_CENT,
        "activer_hx1": False,
    }


def construire_parametres(
    cfg: Dict[str, Any],
) -> Tuple[ParametresSectionA, ParametresSectionB, ParametresSolveur]:
    """Construit les dataclasses de paramètres à partir de l'état de session."""
    frac_fc1 = dict(FRAC_FC1_S6_DEFAUT)
    frac_fc1["H2O"] = float(cfg["fc1_h2o"]) / PCT_CENT

    frac_sep1 = dict(FRAC_SEP1_GATEAU_DEFAUT)
    frac_sep1["H3PO4"] = float(cfg["sep1_h3po4"]) / PCT_CENT
    frac_sep1["H2SO4"] = float(cfg["sep1_h2so4"]) / PCT_CENT
    frac_sep1["H2O"] = float(cfg["sep1_h2o"]) / PCT_CENT

    frac_sep2 = dict(FRAC_SEP2_PRODUIT_DEFAUT)
    frac_sep2["H3PO4"] = float(cfg["sep2_h3po4"]) / PCT_CENT
    frac_sep2["H2SO4"] = float(cfg["sep2_h2so4"]) / PCT_CENT
    frac_sep2["H2O"] = float(cfg["sep2_h2o"]) / PCT_CENT

    params_a = ParametresSectionA(
        conversion_r1=float(cfg["conv_r1_pct"]) / PCT_CENT,
        conversion_r2=float(cfg["conv_r2_pct"]) / PCT_CENT,
        debit_h2so4_s2_th=float(cfg["debit_h2so4"]),
        debit_eau_lavage_s7_th=float(cfg["debit_s7"]),
        frac_fc1_s6=frac_fc1,
        frac_sep1_gateau=frac_sep1,
        frac_sep2_produit=frac_sep2,
    )
    params_b = ParametresSectionB(activer_hx1=bool(cfg["activer_hx1"]))
    solveur = ParametresSolveur()
    return params_a, params_b, solveur


def executer_simulation_complete() -> Dict[str, Any]:
    """Exécute les Sections A et B du moteur Python/, calcule les tables et stocke en session."""
    cfg = st.session_state["params"]
    params_a, params_b, solveur = construire_parametres(cfg)
    activer_hx1 = params_b.activer_hx1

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

    ea, eb = calculer_bilans_energie(res_a, res_b, params_b)
    df_flux = construire_tableau_flux(res_a, res_b)
    df_energie = construire_tableau_energie_gui(res_a, res_b, ea, eb, params_b.nb_echelons)
    df_validation = construire_tableau_validation(
        res_a=res_a,
        res_b_sans_hx1=res_b_sans_hx1,
        res_b_avec_hx1=res_b_avec_hx1,
    )
    df_validation_dwsim = construire_tableau_validation_dwsim(res_a, res_b_sans_hx1)

    sim = {
        "params_a": params_a,
        "params_b": params_b,
        "activer_hx1": activer_hx1,
        "res_a": res_a,
        "res_b": res_b,
        "res_b_sans_hx1": res_b_sans_hx1,
        "res_b_avec_hx1": res_b_avec_hx1,
        "ea": ea,
        "eb": eb,
        "df_flux": df_flux,
        "df_energie": df_energie,
        "df_validation": df_validation,
        "df_validation_dwsim": df_validation_dwsim,
        "nb_runs": int(st.session_state.get("simulation", {}).get("nb_runs", 0)) + 1,
    }
    st.session_state["simulation"] = sim
    return sim


def initialiser_etat() -> None:
    """Initialise les paramètres et exécute une première simulation si absente."""
    if "params" not in st.session_state:
        st.session_state["params"] = parametres_defaut_dict()
    if "simulation" not in st.session_state:
        executer_simulation_complete()


def obtenir_simulation() -> Dict[str, Any]:
    """Garantit la disponibilité des résultats partagés dans `st.session_state`."""
    initialiser_etat()
    return st.session_state["simulation"]


def naviguer_vers(cle_page: str) -> None:
    """Navigue vers une page enregistrée dans `st.session_state['pages']`."""
    pages = st.session_state.get("pages", {})
    if cle_page in pages:
        st.switch_page(pages[cle_page])



def construire_tableau_validation_dwsim(
    res_a: ResultatSectionA,
    res_b: ResultatSectionB,
) -> pd.DataFrame:
    """Construit le tableau de validation comparant les résultats calculés aux résultats DWSIM."""
    refs_dwsim = [
        (
            "Gypse formé (S4, Section A)",
            res_a.indicateurs["gypse_forme_th"],
            284.231,
            3,
            "t/h",
            "281 t/h",
            "Légère variation stœchiométrique ou paramétrique par rapport à DWSIM.",
        ),
        (
            "Acide 28 % P₂O₅ (S11, Section A)",
            res_a.indicateurs["acide_28_th"],
            201.111,
            3,
            "t/h",
            "≈ 201.2 t/h (38.7 % H3PO4)",
            "Légère différence liée à la boucle de recyclage REC-1.",
        ),
        (
            "Acide 52,5 % P₂O₅ total (4 échelons, S19×4)",
            res_b.indicateurs["acide_52_5_total_th"],
            107.400,
            3,
            "t/h",
            "105.8 à 110.3 t/h",
            "Dépend du débit S11 et de la fraction d'évaporation EV-1.",
        ),
        (
            "Eau évaporée concentration (4 échelons, S17×4)",
            res_b.indicateurs["eau_evaporee_total_th"],
            93.800,
            3,
            "t/h",
            "91.3 t/h",
            "Dépend du débit d'eau dans S14 et du taux d'évaporation EV-1.",
        ),
        (
            "Bilan global Section A (sorties S6+S9+S11)",
            res_a.indicateurs["sorties_totales_th"],
            699.900,
            3,
            "t/h",
            "Entrées S1+S2+S7 = 699.9 t/h",
            "Micro-écart dû aux masses molaires ou aux paramètres d'entrée.",
        ),
        (
            "Pertes P₂O₅ au gâteau (S9)",
            res_a.indicateurs["p2o5_total_perdu_gateau_th"],
            8.90,
            2,
            "t/h",
            "—",
            "Variation des pertes solubles/inattaquées dans le gâteau S9.",
        ),
        (
            "Rendement P₂O₅ (Section A)",
            res_a.indicateurs["rendement_p2o5_pct"],
            86.35,
            2,
            "%",
            "—",
            "Variation du rendement d'extraction P₂O₅ selon la conversion et le lavage.",
        ),
        (
            "Titre P₂O₅ de S11",
            res_a.indicateurs["teneur_p2o5_s11_pct"],
            28.02,
            2,
            "%",
            "≈ 28 % P₂O₅",
            "Variation de concentration acide liée au lavage ou à l'attaque.",
        ),
    ]
    lignes: List[Dict[str, object]] = []
    for indicateur, calc, dwsim, dec, unite, repere, expl_ecart in refs_dwsim:
        ecart_pct = 100.0 * (calc - dwsim) / dwsim if dwsim != 0.0 else 0.0
        statut = "OK" if abs(ecart_pct) < 1.0 else "À EXPLIQUER"
        lignes.append(
            {
                "indicateur": indicateur,
                "valeur calculée": f"{calc:.{dec}f}",
                "résultat DWSIM": f"{dwsim:.{dec}f}",
                "unité": unite,
                "écart (%)": f"{ecart_pct:+.3f}",
                "statut": statut,
                "repère PMP": repere,
                "explication": "Conforme (< 1 %)" if statut == "OK" else expl_ecart,
            }
        )
    return pd.DataFrame(lignes)


def generer_excel_bytes(
    df_flux: pd.DataFrame,
    df_validation: pd.DataFrame,
    params_a: ParametresSectionA,
    params_b: ParametresSectionB,
    df_energie: pd.DataFrame | None = None,
) -> bytes:
    """Exporte les flux, le bilan énergétique, la validation et les paramètres dans Excel."""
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
        if df_energie is not None:
            df_energie.to_excel(writer, sheet_name="Energie_Blocs", index=False)
        df_validation.to_excel(writer, sheet_name="Validation", index=False)
        df_params.to_excel(writer, sheet_name="Parametres", index=False)
    buffer.seek(0)
    return buffer.getvalue()


# ---------------------------------------------------------------------------
# Composants HTML communs PMP SimPro (généralisés sur toutes les fenêtres)
# ---------------------------------------------------------------------------


def render_sidebar_pmp() -> None:
    """Affiche la barre latérale PMP SimPro des paramètres opératoires et export Excel."""
    initialiser_etat()
    cfg = dict(st.session_state["params"])

    with st.sidebar:
        st.header("Paramètres opératoires")

        st.subheader("Réactions & Alimentation (Section A)")
        conv_r1_pct = st.slider(
            "Conversion R1 — Ca3(PO4)2 (%)",
            75.0,
            100.0,
            float(cfg["conv_r1_pct"]),
            0.5,
            key="sb_conv_r1",
        )
        conv_r2_pct = st.slider(
            "Conversion R2 — CaCO3 (%)",
            80.0,
            100.0,
            float(cfg["conv_r2_pct"]),
            0.5,
            key="sb_conv_r2",
        )
        debit_h2so4 = st.number_input(
            "Débit H2SO4 dans S2 (t/h)",
            min_value=80.0,
            max_value=240.0,
            value=float(cfg["debit_h2so4"]),
            step=1.0,
            key="sb_h2so4",
        )
        debit_s7 = st.number_input(
            "Eau de lavage S7 (t/h)",
            min_value=100.0,
            max_value=320.0,
            value=float(cfg["debit_s7"]),
            step=1.0,
            key="sb_s7",
        )

        st.subheader("Fractions de séparation (Section A)")
        with st.expander("FC-1, SEP-1 et SEP-2", expanded=False):
            fc1_h2o = st.slider(
                "FC-1 : fraction H2O vers S6 (%)",
                5.0,
                25.0,
                float(cfg["fc1_h2o"]),
                0.1,
                key="sb_fc1_h2o",
            )
            sep1_h3po4 = st.slider(
                "SEP-1 : H3PO4 vers gâteau S9 (%)",
                0.5,
                10.0,
                float(cfg["sep1_h3po4"]),
                0.05,
                key="sb_sep1_h3po4",
            )
            sep1_h2so4 = st.slider(
                "SEP-1 : H2SO4 vers gâteau S9 (%)",
                0.5,
                10.0,
                float(cfg["sep1_h2so4"]),
                0.05,
                key="sb_sep1_h2so4",
            )
            sep1_h2o = st.slider(
                "SEP-1 : H2O vers gâteau S9 (%)",
                5.0,
                30.0,
                float(cfg["sep1_h2o"]),
                0.1,
                key="sb_sep1_h2o",
            )
            sep2_h3po4 = st.slider(
                "SEP-2 : H3PO4 vers produit S11 (%)",
                15.0,
                50.0,
                float(cfg["sep2_h3po4"]),
                0.1,
                key="sb_sep2_h3po4",
            )
            sep2_h2so4 = st.slider(
                "SEP-2 : H2SO4 vers produit S11 (%)",
                15.0,
                50.0,
                float(cfg["sep2_h2so4"]),
                0.1,
                key="sb_sep2_h2so4",
            )
            sep2_h2o = st.slider(
                "SEP-2 : H2O vers produit S11 (%)",
                10.0,
                45.0,
                float(cfg["sep2_h2o"]),
                0.1,
                key="sb_sep2_h2o",
            )

        st.subheader("Concentration (Section B)")
        activer_hx1 = st.toggle(
            "Activer le préchauffeur HX-1",
            value=bool(cfg["activer_hx1"]),
            key="sb_hx1",
        )

        nouveaux_params = {
            "conv_r1_pct": conv_r1_pct,
            "conv_r2_pct": conv_r2_pct,
            "debit_h2so4": debit_h2so4,
            "debit_s7": debit_s7,
            "fc1_h2o": fc1_h2o,
            "sep1_h3po4": sep1_h3po4,
            "sep1_h2so4": sep1_h2so4,
            "sep1_h2o": sep1_h2o,
            "sep2_h3po4": sep2_h3po4,
            "sep2_h2so4": sep2_h2so4,
            "sep2_h2o": sep2_h2o,
            "activer_hx1": activer_hx1,
        }
        if nouveaux_params != st.session_state["params"]:
            st.session_state["params"] = nouveaux_params
            executer_simulation_complete()

        sim = obtenir_simulation()
        st.divider()
        excel_bytes = generer_excel_bytes(
            sim["df_flux"],
            sim["df_validation"],
            sim["params_a"],
            sim["params_b"],
            df_energie=sim["df_energie"],
        )
        st.download_button(
            label="Exporter le bilan Excel (.xlsx)",
            data=excel_bytes,
            file_name="bilan_acide_phosphorique_PMP.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            width="stretch",
        )


def render_header_pmp(cle_page_active: str) -> None:
    """Affiche la navbar supérieure PMP SimPro et les boutons de navigation horizontaux."""
    st.markdown(
        """
        <div class="pmp-navbar">
          <div class="pmp-brand">
            <div class="pmp-logo">P</div>
            <div>
              <div class="pmp-brand-title">PMP SimPro</div>
              <div class="pmp-brand-sub">Simulateur d'Acide Phosphorique • Procédé Dihydrate</div>
            </div>
          </div>
          <div class="pmp-status-pill">
            <span class="pmp-dot"></span>
            <span>Connecté (CoolProp &amp; Wegstein)</span>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    nav_cols = st.columns(len(PAGES_NAV))
    for col, (cle_page, libelle) in zip(nav_cols, PAGES_NAV):
        est_actif = cle_page_active == cle_page
        if col.button(
            libelle,
            key=f"pmp_nav_{cle_page}_{cle_page_active}",
            type="primary" if est_actif else "secondary",
            width="stretch",
        ):
            naviguer_vers(cle_page)


def render_page_banner(titre: str, sous_titre: str) -> None:
    """Affiche un bandeau de titre HTML homogène PMP SimPro en haut d'une fenêtre."""
    st.markdown(
        f"""
        <div class="pmp-page-banner">
          <h2>{titre}</h2>
          <p>{sous_titre}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_kpi_bandeau(res_a: ResultatSectionA, res_b: ResultatSectionB) -> None:
    """Affiche le bandeau de 5 cartes KPI glassmorphiques PMP SimPro."""
    st.markdown(
        f"""
        <div class="pmp-kpi-grid">
          <div class="pmp-kpi-card">
            <div class="pmp-kpi-label"><span>Gypse formé (S4)</span><span>⛰️</span></div>
            <div class="pmp-kpi-value">{res_a.indicateurs['gypse_forme_th']:.2f} t/h</div>
            <span class="pmp-kpi-badge">Section A • Nominal</span>
          </div>
          <div class="pmp-kpi-card">
            <div class="pmp-kpi-label"><span>Acide 28 % P₂O₅ (S11)</span><span>⚗️</span></div>
            <div class="pmp-kpi-value">{res_a.indicateurs['acide_28_th']:.2f} t/h</div>
            <span class="pmp-kpi-badge">↑ {res_a.indicateurs['teneur_p2o5_s11_pct']:.2f} % P₂O₅</span>
          </div>
          <div class="pmp-kpi-card">
            <div class="pmp-kpi-label"><span>Acide 52.5 % (4 échelons)</span><span>🧪</span></div>
            <div class="pmp-kpi-value">{res_b.indicateurs['acide_52_5_total_th']:.2f} t/h</div>
            <span class="pmp-kpi-badge">↑ {res_b.indicateurs['teneur_p2o5_s19_pct']:.2f} % P₂O₅</span>
          </div>
          <div class="pmp-kpi-card">
            <div class="pmp-kpi-label"><span>Vapeur H-1 / échelon</span><span>💨</span></div>
            <div class="pmp-kpi-value">{res_b.indicateurs['vapeur_h1_echelon_th']:.2f} t/h</div>
            <span class="pmp-kpi-badge pmp-kpi-badge-amber">⚡ {res_b.indicateurs['q_h1_mw']:.2f} MW</span>
          </div>
          <div class="pmp-kpi-card">
            <div class="pmp-kpi-label"><span>Pertes P₂O₅ gâteau S9</span><span>📉</span></div>
            <div class="pmp-kpi-value">{res_a.indicateurs['p2o5_total_perdu_gateau_th']:.2f} t/h</div>
            <span class="pmp-kpi-badge">Rdt P₂O₅ {res_a.indicateurs['rendement_p2o5_pct']:.1f} %</span>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_validation_html(df_validation: pd.DataFrame) -> None:
    """Affiche le tableau de validation HTML stylisé avec badges OK / À EXPLIQUER."""
    col_ref = "résultat DWSIM" if "résultat DWSIM" in df_validation.columns else "valeur attendue"
    titre_ref = "Résultat DWSIM" if col_ref == "résultat DWSIM" else "Valeur attendue"
    rows_html: List[str] = []
    for _, row in df_validation.iterrows():
        badge_cls = "pill-ok" if row["statut"] == "OK" else "pill-warn"
        rows_html.append(
            f"<tr>"
            f"<td><strong>{row['indicateur']}</strong></td>"
            f"<td style='font-variant-numeric:tabular-nums'>{row['valeur calculée']}</td>"
            f"<td style='font-variant-numeric:tabular-nums'>{row[col_ref]}</td>"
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
                <th>{titre_ref}</th>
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


def render_footer_pmp() -> None:
    """Affiche le pied de page PMP SimPro."""
    st.markdown(
        """
        <div class="pmp-footer">
          PMP SimPro • Groupe 14 (EC 2026) • DWSIM 9.0.5, CoolProp &amp; Solveur Wegstein • Procédé Dihydrate
        </div>
        """,
        unsafe_allow_html=True,
    )


# ---------------------------------------------------------------------------
# Primitives graphiques style DWSIM et graphiques scientifiques
# ---------------------------------------------------------------------------

_DWSIM_LINE = "#5A7D9A"
_DWSIM_FILL = "#DCEAF7"
_DWSIM_BORDER = "#4C729B"
_DWSIM_TEXT = "#1E293B"
_DWSIM_ENERGY_FILL = "#FEF08A"
_DWSIM_ENERGY_EDGE = "#CA8A04"
_DWSIM_RECYCLE = "#EA580C"


def _dwsim_pipe(
    ax: plt.Axes,
    points: List[Tuple[float, float]],
    color: str = _DWSIM_LINE,
    lw: float = 1.35,
    linestyle: str = "-",
) -> None:
    """Trace une conduite orthogonale style DWSIM."""
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    ax.plot(xs, ys, color=color, lw=lw, linestyle=linestyle, zorder=2)


def _dwsim_stream_tag(
    ax: plt.Axes,
    x: float,
    y: float,
    nom: str,
    sous_texte: str = "",
    couleur_fond: str = "#DCEAF7",
    couleur_bord: str = _DWSIM_BORDER,
    decalage_y: float = -0.36,
) -> None:
    """Dessine le chevron de courant matière style DWSIM et son étiquette."""
    w, h = 0.42, 0.22
    poly = patches.Polygon(
        [
            (x - w / 2, y - h / 2),
            (x + w / 4, y - h / 2),
            (x + w / 2, y),
            (x + w / 4, y + h / 2),
            (x - w / 2, y + h / 2),
            (x - w / 4, y),
        ],
        closed=True,
        facecolor=couleur_fond,
        edgecolor=couleur_bord,
        linewidth=1.1,
        zorder=5,
    )
    ax.add_patch(poly)
    texte = f"{nom}\n{sous_texte}" if sous_texte else nom
    ax.text(
        x,
        y + decalage_y,
        texte,
        ha="center",
        va="top" if decalage_y < 0 else "bottom",
        fontsize=6.6,
        color=_DWSIM_TEXT,
        fontweight="semibold",
        zorder=6,
        bbox=dict(boxstyle="round,pad=0.12", facecolor="white", edgecolor="none", alpha=0.88),
    )


def _dwsim_energy_stream(
    ax: plt.Axes,
    x_start: float,
    y_start: float,
    y_knee: float,
    x_end: float,
    nom_e: str,
    valeur_kw: float,
    sous_note: str = "",
) -> None:
    """Dessine un courant d'énergie style DWSIM (flèche jaune + éclair + kW)."""
    _dwsim_pipe(
        ax,
        [(x_start, y_start), (x_start, y_knee), (x_end - 0.35, y_knee)],
        color=_DWSIM_LINE,
        lw=1.2,
    )
    arrow = patches.FancyArrow(
        x_end - 0.38,
        y_knee,
        0.34,
        0.0,
        width=0.11,
        head_width=0.22,
        head_length=0.16,
        facecolor=_DWSIM_ENERGY_FILL,
        edgecolor=_DWSIM_ENERGY_EDGE,
        linewidth=1.0,
        zorder=5,
    )
    ax.add_patch(arrow)
    label_kw = f"{valeur_kw:,.1f} kW".replace(",", " ")
    txt = f"⚡ {nom_e}\n{label_kw}" + (f"\n{sous_note}" if sous_note else "")
    ax.text(
        x_end - 0.15,
        y_knee - 0.22,
        txt,
        ha="center",
        va="top",
        fontsize=6.5,
        color="#92400E",
        fontweight="bold",
        zorder=6,
        bbox=dict(boxstyle="round,pad=0.15", facecolor="#FFFBEB", edgecolor="#FDE68A", lw=0.7),
    )


def _dwsim_vessel(
    ax: plt.Axes,
    cx: float,
    cy: float,
    w: float,
    h: float,
    code_interne: str,
    label_bas: str,
    avec_croix: bool = True,
) -> None:
    """Dessine un réacteur RCONV ou séparateur CS style DWSIM (cuve à fonds bombés)."""
    body = patches.FancyBboxPatch(
        (cx - w / 2, cy - h / 2),
        w,
        h,
        boxstyle=f"round,pad=0.0,rounding_size={w * 0.32}",
        facecolor=_DWSIM_FILL,
        edgecolor=_DWSIM_BORDER,
        linewidth=1.4,
        zorder=4,
    )
    ax.add_patch(body)
    if avec_croix:
        x0, x1 = cx - w * 0.34, cx + w * 0.34
        y0, y1 = cy - h * 0.10, cy + h * 0.28
        ax.plot([x0, x1, x1, x0, x0], [y0, y0, y1, y1, y0], color=_DWSIM_BORDER, lw=0.9, zorder=5)
        ax.plot([x0, x1], [y0, y1], color=_DWSIM_BORDER, lw=0.9, zorder=5)
        ax.plot([x0, x1], [y1, y0], color=_DWSIM_BORDER, lw=0.9, zorder=5)
    ax.text(cx, cy - h * 0.28, code_interne, ha="center", va="center", fontsize=7.0, fontweight="bold", color=_DWSIM_TEXT, zorder=6)
    ax.text(cx, cy - h / 2 - 0.18, label_bas, ha="center", va="top", fontsize=7.2, fontweight="bold", color=_DWSIM_TEXT, zorder=6)


def _dwsim_mixer(
    ax: plt.Axes,
    cx: float,
    cy: float,
    w: float,
    h: float,
    label_bas: str,
    inverser: bool = False,
) -> None:
    """Dessine un mélangeur (MIX) ou diviseur (SPL) trapézoïdal style DWSIM."""
    if not inverser:
        pts = [
            (cx - w / 2, cy - h / 2),
            (cx + w / 2, cy - h * 0.28),
            (cx + w / 2, cy + h * 0.28),
            (cx - w / 2, cy + h / 2),
        ]
    else:
        pts = [
            (cx - w / 2, cy - h * 0.28),
            (cx + w / 2, cy - h / 2),
            (cx + w / 2, cy + h / 2),
            (cx - w / 2, cy + h * 0.28),
        ]
    poly = patches.Polygon(pts, closed=True, facecolor=_DWSIM_FILL, edgecolor=_DWSIM_BORDER, linewidth=1.4, zorder=4)
    ax.add_patch(poly)
    ax.text(cx, cy - h / 2 - 0.18, label_bas, ha="center", va="top", fontsize=7.2, fontweight="bold", color=_DWSIM_TEXT, zorder=6)


def _dwsim_diamond_hx(
    ax: plt.Axes,
    cx: float,
    cy: float,
    r: float,
    lettre: str,
    label_bas: str,
    actif: bool = True,
) -> None:
    """Dessine un échangeur Heater (H) / Cooler (C) en losange style DWSIM."""
    pts = [(cx, cy + r), (cx + r, cy), (cx, cy - r), (cx - r, cy)]
    poly = patches.Polygon(
        pts,
        closed=True,
        facecolor=_DWSIM_FILL if actif else "#F1F5F9",
        edgecolor=_DWSIM_BORDER if actif else "#94A3B8",
        linewidth=1.4,
        linestyle="-" if actif else "--",
        zorder=4,
    )
    ax.add_patch(poly)
    ax.text(cx, cy, lettre, ha="center", va="center", fontsize=8.5, fontweight="bold", color=_DWSIM_TEXT, zorder=6)
    ax.text(cx, cy - r - 0.18, label_bas, ha="center", va="top", fontsize=7.2, fontweight="bold", color=_DWSIM_TEXT, zorder=6)


def _dwsim_hx_coil(
    ax: plt.Axes,
    cx: float,
    cy: float,
    r: float,
    label_bas: str,
    actif: bool = True,
) -> None:
    """Dessine un échangeur tubulaire (cercle + serpentin) style DWSIM pour HX-1."""
    circ = patches.Circle(
        (cx, cy),
        r,
        facecolor=_DWSIM_FILL if actif else "#F1F5F9",
        edgecolor=_DWSIM_BORDER if actif else "#94A3B8",
        linewidth=1.4,
        linestyle="-" if actif else "--",
        zorder=4,
    )
    ax.add_patch(circ)
    coil_pts = [
        (cx - r * 0.72, cy + r * 0.28),
        (cx - r * 0.25, cy + r * 0.28),
        (cx + r * 0.25, cy - r * 0.28),
        (cx - r * 0.25, cy - r * 0.28),
        (cx + r * 0.25, cy + r * 0.28),
        (cx + r * 0.72, cy + r * 0.28),
    ]
    _dwsim_pipe(ax, coil_pts, color=_DWSIM_BORDER if actif else "#94A3B8", lw=1.15)
    ax.text(cx, cy - r - 0.16, label_bas, ha="center", va="top", fontsize=7.0, fontweight="bold", color=_DWSIM_TEXT, zorder=6)


def _dwsim_recycle(ax: plt.Axes, cx: float, cy: float, nom: str) -> None:
    """Dessine un bloc de recyclage (cercle vert avec R) style DWSIM."""
    circ = patches.Circle((cx, cy), 0.34, facecolor="#4ADE80", edgecolor="#15803D", linewidth=1.5, zorder=5)
    ax.add_patch(circ)
    ax.text(cx, cy, "R", ha="center", va="center", fontsize=9.0, fontweight="bold", color="white", zorder=6)
    ax.text(cx, cy - 0.44, nom, ha="center", va="top", fontsize=6.8, fontweight="bold", color="#166534", zorder=6)


def tracer_schema_flowsheet(
    res_a: ResultatSectionA,
    res_b: ResultatSectionB,
    activer_hx1: bool,
    ea: Dict[str, Dict[str, float]] | None = None,
    eb: Dict[str, Dict[str, float]] | None = None,
) -> plt.Figure:
    """Génère le flowsheet unifié (Sections A + B) dans le style DWSIM."""
    if ea is None or eb is None:
        ea_calc, eb_calc = calculer_bilans_energie(res_a, res_b, ParametresSectionB(activer_hx1=activer_hx1))
        ea = ea_calc
        eb = eb_calc

    fig, ax = plt.subplots(figsize=(23, 8.6))
    fig.patch.set_facecolor("white")
    ax.set_facecolor("white")
    ax.set_xlim(0, 40.5)
    ax.set_ylim(0.5, 13.8)
    ax.set_xticks(np.arange(0, 41, 1))
    ax.set_yticks(np.arange(1, 14, 1))
    ax.grid(True, color="#F1F5F9", linewidth=0.7, zorder=0)
    for spine in ax.spines.values():
        spine.set_color("#E2E8F0")
    ax.tick_params(labelbottom=False, labelleft=False, length=0)

    fa = res_a.flux
    fb = res_b.flux

    def txt_a(nom: str) -> str:
        fl = fa[nom]
        return f"{fl.debit_total_th():.1f} t/h | {fl.temperature_c:.1f}°C"

    def txt_b(nom: str) -> str:
        fl = fb[nom]
        return f"{fl.debit_total_th():.1f} t/h | {fl.temperature_c:.1f}°C"

    ax.text(
        0.5,
        13.35,
        "Flowsheet complet du procédé (Style DWSIM) — Attaque, Filtration, Concentration & Boucles de Recyclage R-1 / R-2",
        fontsize=11.0,
        fontweight="bold",
        color="#0F172A",
    )

    # Équipements Section A
    _dwsim_mixer(ax, 3.6, 10.6, 0.62, 0.95, "MIX-1")
    _dwsim_vessel(ax, 6.4, 11.1, 0.85, 1.45, "C", "RCONV-1")
    _dwsim_mixer(ax, 9.4, 10.3, 0.62, 0.88, "MIX-2")
    _dwsim_vessel(ax, 12.1, 9.6, 0.85, 1.45, "CS", "CS-1")
    _dwsim_diamond_hx(ax, 15.4, 10.1, 0.45, "C", "CL-1")
    _dwsim_mixer(ax, 18.4, 10.1, 0.62, 0.88, "MIX-3")
    _dwsim_vessel(ax, 21.1, 9.5, 0.85, 1.45, "CS", "CS-2")
    _dwsim_vessel(ax, 24.1, 7.6, 0.85, 1.45, "CS", "CS-3")

    # Équipements Section B
    _dwsim_diamond_hx(ax, 27.6, 11.8, 0.45, "C", "CL-4")
    _dwsim_hx_coil(ax, 31.8, 12.1, 0.54, f"HX-1 ({'Actif' if activer_hx1 else 'Bypass'})", actif=activer_hx1)
    _dwsim_mixer(ax, 28.8, 7.7, 0.62, 0.88, "MIX-4")
    _dwsim_vessel(ax, 31.8, 7.6, 0.85, 1.45, "CS", "CS-4")
    _dwsim_diamond_hx(ax, 35.4, 8.2, 0.45, "C", "CL-2")
    _dwsim_diamond_hx(ax, 34.8, 4.9, 0.43, "C", "CL-3")
    _dwsim_mixer(ax, 36.6, 4.9, 0.58, 0.82, "SPL-1", inverser=True)
    _dwsim_diamond_hx(ax, 38.4, 4.3, 0.43, "H", "HT-1")

    # Conduites & Tags Section A
    _dwsim_pipe(ax, [(0.8, 12.1), (2.7, 12.1), (2.7, 10.9), (3.29, 10.9)])
    _dwsim_stream_tag(ax, 1.65, 12.1, "S1", txt_a("S1"))
    _dwsim_pipe(ax, [(0.8, 10.6), (3.29, 10.6)])
    _dwsim_stream_tag(ax, 1.65, 10.6, "S2", txt_a("S2"))
    _dwsim_pipe(ax, [(0.8, 9.1), (2.7, 9.1), (2.7, 10.3), (3.29, 10.3)])
    _dwsim_stream_tag(ax, 1.65, 9.1, "S13", txt_a("S13"))

    _dwsim_pipe(ax, [(3.91, 10.6), (5.5, 10.6), (5.5, 11.1), (5.97, 11.1)])
    _dwsim_stream_tag(ax, 4.75, 10.6, "S3", txt_a("S3"))

    _dwsim_pipe(ax, [(6.83, 11.55), (8.4, 11.55), (8.4, 10.55), (9.09, 10.55)])
    _dwsim_stream_tag(ax, 7.65, 11.55, "7", "")
    _dwsim_pipe(ax, [(6.83, 10.65), (7.3, 10.65), (7.3, 9.7), (8.4, 9.7), (8.4, 10.05), (9.09, 10.05)])
    _dwsim_stream_tag(ax, 7.85, 9.7, "8", "")
    _dwsim_pipe(ax, [(9.71, 10.3), (10.7, 10.3), (10.7, 9.6), (11.67, 9.6)])
    _dwsim_stream_tag(ax, 10.7, 9.6, "S4", txt_a("S4"))

    _dwsim_pipe(ax, [(12.53, 10.1), (14.95, 10.1)])
    _dwsim_stream_tag(ax, 13.75, 10.1, "S5", txt_a("S5"))
    _dwsim_pipe(ax, [(12.53, 9.1), (13.3, 9.1), (13.3, 7.6), (14.7, 7.6)])
    _dwsim_stream_tag(ax, 14.0, 7.6, "S6", txt_a("S6"))

    _dwsim_pipe(ax, [(15.85, 10.1), (18.09, 10.1)])
    _dwsim_stream_tag(ax, 16.95, 10.1, "S5-B", "")
    _dwsim_pipe(ax, [(16.4, 11.1), (17.6, 11.1), (17.6, 10.35), (18.09, 10.35)])
    _dwsim_stream_tag(ax, 16.95, 11.1, "S7", txt_a("S7"), decalage_y=0.22)

    _dwsim_pipe(ax, [(18.71, 10.1), (19.6, 10.1), (19.6, 9.5), (20.67, 9.5)])
    _dwsim_stream_tag(ax, 19.65, 9.5, "S8", txt_a("S8"))
    _dwsim_pipe(ax, [(21.53, 10.0), (22.3, 10.0), (22.3, 10.5), (23.7, 10.5)])
    _dwsim_stream_tag(ax, 23.0, 10.5, "S9", txt_a("S9"), decalage_y=0.22)
    _dwsim_pipe(ax, [(21.53, 9.0), (22.4, 9.0), (22.4, 7.6), (23.67, 7.6)])
    _dwsim_stream_tag(ax, 22.9, 7.6, "S10", txt_a("S10"))

    _dwsim_pipe(ax, [(24.53, 8.1), (26.5, 8.1), (26.5, 11.8), (27.15, 11.8)])
    _dwsim_stream_tag(ax, 25.55, 8.1, "S11", txt_a("S11"))
    _dwsim_pipe(ax, [(24.53, 7.1), (25.4, 7.1), (25.4, 3.6), (26.6, 3.6)])
    _dwsim_stream_tag(ax, 26.0, 3.6, "S12", txt_a("S12"))

    _dwsim_pipe(ax, [(26.6, 3.6), (26.6, 2.5), (10.74, 2.5)], color=_DWSIM_RECYCLE, lw=1.2, linestyle=":")
    _dwsim_recycle(ax, 10.4, 2.5, "R-1")
    _dwsim_pipe(ax, [(10.06, 2.5), (0.45, 2.5), (0.45, 9.1), (0.8, 9.1)], color=_DWSIM_RECYCLE, lw=1.2, linestyle=":")

    # Conduites & Tags Section B
    _dwsim_pipe(ax, [(28.05, 11.8), (28.35, 11.8), (28.35, 9.6), (29.8, 9.6), (29.8, 12.95), (31.05, 12.95), (31.05, 12.1), (31.26, 12.1)])
    _dwsim_stream_tag(ax, 29.05, 9.6, "S14", txt_b("S14"))
    _dwsim_pipe(ax, [(31.8, 11.56), (31.8, 9.6), (30.4, 9.6), (30.4, 8.8), (28.1, 8.8), (28.1, 7.95), (28.49, 7.95)])
    _dwsim_stream_tag(ax, 31.1, 9.6, "S15", txt_b("S15"))

    _dwsim_pipe(ax, [(30.1, 12.1), (31.26, 12.1)])
    _dwsim_stream_tag(ax, 30.2, 12.1, "CONDENSAT-H", "", decalage_y=0.22)
    _dwsim_pipe(ax, [(32.34, 12.1), (34.4, 12.1)])
    _dwsim_stream_tag(ax, 33.6, 12.1, "CONDENSAT-80°", "", decalage_y=0.22)

    _dwsim_pipe(ax, [(27.1, 6.8), (28.1, 6.8), (28.1, 7.45), (28.49, 7.45)])
    _dwsim_stream_tag(ax, 27.55, 6.8, "S21", txt_b("S21"))
    _dwsim_pipe(ax, [(29.11, 7.7), (31.37, 7.7)])
    _dwsim_stream_tag(ax, 30.25, 7.7, "S16", txt_b("S16"))

    _dwsim_pipe(ax, [(32.23, 8.2), (34.95, 8.2)])
    _dwsim_stream_tag(ax, 33.65, 8.2, "S17", txt_b("S17"))
    _dwsim_pipe(ax, [(35.85, 8.2), (38.2, 8.2)])
    _dwsim_stream_tag(ax, 37.3, 8.2, "CONDENSAT 40°", txt_b("S_cond_C1"))

    _dwsim_pipe(ax, [(32.23, 7.1), (33.1, 7.1), (33.1, 4.9), (34.37, 4.9)])
    _dwsim_stream_tag(ax, 33.7, 4.9, "S18b", f"{fb['S18'].debit_total_th() + fb['S19'].debit_total_th():.1f} t/h")
    _dwsim_pipe(ax, [(35.23, 4.9), (36.31, 4.9)])
    _dwsim_stream_tag(ax, 35.75, 4.9, "S18c", "")
    _dwsim_pipe(ax, [(36.89, 5.15), (37.5, 5.15), (37.5, 5.5), (38.9, 5.5)])
    _dwsim_stream_tag(ax, 38.2, 5.5, "S19", txt_b("S19"), decalage_y=0.22)
    _dwsim_pipe(ax, [(36.89, 4.65), (37.4, 4.65), (37.4, 4.3), (37.97, 4.3)])
    _dwsim_stream_tag(ax, 37.45, 4.3, "S18", "")
    _dwsim_pipe(ax, [(38.83, 4.3), (39.8, 4.3)])
    _dwsim_stream_tag(ax, 39.4, 4.3, "S21b", txt_b("S21"))

    _dwsim_pipe(ax, [(39.8, 4.3), (39.8, 1.5), (27.6, 1.5), (27.6, 2.5), (27.54, 2.5)], color=_DWSIM_RECYCLE, lw=1.2, linestyle=":")
    _dwsim_recycle(ax, 27.2, 2.5, "R-2")
    _dwsim_pipe(ax, [(26.86, 2.5), (26.7, 2.5), (26.7, 6.8), (27.1, 6.8)], color=_DWSIM_RECYCLE, lw=1.2, linestyle=":")

    # Courants d'énergie E1..E12
    q_cl4_kw = eb["HX-1"]["m_cp_sortie_kw_k"] * (fb["S14"].temperature_c - fa["S11"].temperature_c)

    _dwsim_energy_stream(ax, 6.4, 10.37, 7.6, 7.6, "E1", ea["R-1"]["q_total_kw"], f"Q_rxn={ea['R-1']['q_rxn_mw']:.1f} MW")
    _dwsim_energy_stream(ax, 12.1, 8.87, 6.6, 13.3, "E2", ea["FC-1"]["q_sensible_kw"])
    _dwsim_energy_stream(ax, 15.4, 9.65, 8.2, 16.6, "E3", 0.0)
    _dwsim_energy_stream(ax, 21.1, 8.77, 6.4, 22.3, "E4", ea["SEP-1"]["q_sensible_kw"])
    _dwsim_energy_stream(ax, 24.1, 6.87, 5.3, 25.3, "E5", ea["SEP-2"]["q_sensible_kw"])
    _dwsim_energy_stream(ax, 27.6, 11.35, 10.3, 28.8, "E12", q_cl4_kw)
    _dwsim_energy_stream(ax, 31.8, 6.87, 5.8, 32.9, "E6", eb["EV-1"]["q_evap_kw"])
    _dwsim_energy_stream(ax, 35.4, 7.75, 6.6, 36.6, "E8", eb["C-1"]["q_kw"])
    _dwsim_energy_stream(ax, 34.8, 4.47, 3.1, 35.8, "E9", 0.0)
    _dwsim_energy_stream(ax, 38.4, 3.87, 2.4, 39.4, "E10", eb["H-1"]["q_kw"])

    fig.tight_layout()
    return fig


def render_image_inline(
    image_bytes: bytes,
    caption: str = "",
    mime: str = "image/png",
) -> None:
    """Affiche une image encodée en base64 inline (évite la route /media/ de Starlette)."""
    b64 = base64.b64encode(image_bytes).decode("ascii")
    caption_html = (
        f'<figcaption style="text-align:center;color:#94A3B8;font-size:0.85rem;margin-top:0.45rem;">'
        f"{html.escape(caption)}</figcaption>"
        if caption
        else ""
    )
    st.markdown(
        f"""
        <figure style="margin:0.5rem 0 1.25rem 0;">
          <img src="data:{mime};base64,{b64}"
               style="width:100%;height:auto;border-radius:10px;border:1px solid #334155;background:#FFFFFF;display:block;" />
          {caption_html}
        </figure>
        """,
        unsafe_allow_html=True,
    )


def render_pyplot_inline(fig: plt.Figure, caption: str = "") -> None:
    """Convertit une figure Matplotlib en PNG inline et ferme la figure."""
    buf = BytesIO()
    fig.savefig(buf, format="png", dpi=150, bbox_inches="tight")
    plt.close(fig)
    render_image_inline(buf.getvalue(), caption=caption)


def render_schema_flowsheet(
    res_a: ResultatSectionA,
    res_b: ResultatSectionB,
    activer_hx1: bool,
) -> None:
    """Affiche le schéma DWSIM annoté (Sections A et B) puis le flowsheet dynamique."""
    st.subheader("Schéma du procédé DWSIM — Sections A et B")
    chemin_image = ASSETS_DIR / "flowsheet_dwsim_ab.png"
    if chemin_image.exists():
        render_image_inline(
            chemin_image.read_bytes(),
            caption=(
                "Flowsheet DWSIM annoté : Zone de cristallisation du gypse (Section A) "
                "et Zone d'évaporation / concentration (Section B)."
            ),
        )

    st.subheader("Schéma dynamique du procédé (Style DWSIM — Sections A et B)")
    fig_schema = tracer_schema_flowsheet(res_a, res_b, activer_hx1)
    render_pyplot_inline(fig_schema)


def tracer_convergence(
    hist_a: List[Dict[str, float]],
    hist_b: List[Dict[str, float]],
) -> plt.Figure:
    """Trace l'historique de convergence Wegstein des deux boucles (thème sombre PMP SimPro)."""
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.3))
    fig.patch.set_facecolor("#111927")
    donnees = [
        ("Section A — Boucle REC-1 (S13 = S12)", hist_a, "#38BDF8"),
        ("Section B — Boucle de circulation (S21)", hist_b, "#F59E0B"),
    ]
    for ax, (titre, hist, couleur) in zip(axes, donnees):
        ax.set_facecolor("#162032")
        df_h = pd.DataFrame(hist)
        ax.semilogy(df_h["iteration"], df_h["erreur_rel"], marker="o", markersize=6, color=couleur, lw=2.3)
        ax.axhline(
            ParametresSolveur().tolerance_relative,
            color="#EF4444",
            linestyle="--",
            lw=1.3,
            label=f"Tolérance ({ParametresSolveur().tolerance_relative:.0e})",
        )
        ax.set_title(titre, fontsize=10.5, fontweight="bold", color="#F1F5F9", pad=10)
        ax.set_xlabel("Itération", color="#94A3B8", fontsize=9)
        ax.set_ylabel("Erreur relative max", color="#94A3B8", fontsize=9)
        ax.tick_params(colors="#CBD5E1", labelsize=8.5)
        for spine in ax.spines.values():
            spine.set_color("#283548")
        ax.grid(True, which="both", color="#263348", alpha=0.7, linewidth=0.7)
        leg = ax.legend(facecolor="#0F172A", edgecolor="#334155", labelcolor="#E2E8F0", fontsize=8.5)
        leg.get_frame().set_alpha(0.9)

    fig.tight_layout(pad=1.2)
    return fig
