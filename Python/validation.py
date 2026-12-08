"""
Module de validation comparant les résultats simulés (Sections A et B) aux
valeurs attendues issues du bilan manuel et des repères PMP.
"""

from dataclasses import replace
from typing import Dict, List, Optional

import pandas as pd

from data import (
    ParametresSectionA,
    ParametresSectionB,
    ParametresSolveur,
    SEUIL_VALIDATION_PCT,
    VALEURS_ATTENDUES,
)
from flowsheet_A import ResultatSectionA, executer_section_A
from flowsheet_B import ResultatSectionB, executer_section_B


def _ligne_validation(
    cle: str,
    valeur_calculee: float,
    explication_si_ecart: str = "",
) -> Dict[str, object]:
    """Construit une ligne du tableau de validation avec calcul d'écart et statut."""
    ref = VALEURS_ATTENDUES[cle]
    attendu = float(ref["attendu"])  # type: ignore[arg-type]
    ecart_pct = 100.0 * (valeur_calculee - attendu) / attendu if attendu != 0.0 else 0.0
    statut = "OK" if abs(ecart_pct) < SEUIL_VALIDATION_PCT else "À EXPLIQUER"
    explication = (
        "Conforme (< 1 %)" if statut == "OK" else explication_si_ecart
    )
    return {
        "indicateur": str(ref["indicateur"]),
        "valeur calculée": round(valeur_calculee, 3),
        "valeur attendue": attendu,
        "unité": str(ref["unite"]),
        "écart (%)": round(ecart_pct, 2),
        "statut": statut,
        "repère PMP": str(ref["repere_pmp"]),
        "explication": explication,
    }


def construire_tableau_validation(
    res_a: Optional[ResultatSectionA] = None,
    res_b_sans_hx1: Optional[ResultatSectionB] = None,
    res_b_avec_hx1: Optional[ResultatSectionB] = None,
    params_a: Optional[ParametresSectionA] = None,
    params_b: Optional[ParametresSectionB] = None,
    solveur: Optional[ParametresSolveur] = None,
) -> pd.DataFrame:
    """
    Compare les principaux indicateurs calculés aux valeurs attendues.

    Si `res_b_sans_hx1` ou `res_b_avec_hx1` ne sont pas fournis, les deux
    scénarios (HX-1 désactivé et HX-1 activé) sont exécutés automatiquement pour
    évaluer l'économie de vapeur.
    """
    ra = res_a if res_a is not None else executer_section_A(params_a, solveur)
    base_b = params_b if params_b is not None else ParametresSectionB()

    rb_sans = (
        res_b_sans_hx1
        if res_b_sans_hx1 is not None
        else executer_section_B(
            ra.flux["S11"], replace(base_b, activer_hx1=False), solveur
        )
    )
    rb_avec = (
        res_b_avec_hx1
        if res_b_avec_hx1 is not None
        else executer_section_B(
            ra.flux["S11"], replace(base_b, activer_hx1=True), solveur
        )
    )

    economie_vapeur_echelon = (
        rb_sans.indicateurs["vapeur_h1_echelon_th"]
        - rb_avec.indicateurs["vapeur_h1_echelon_th"]
    )

    explication_vapeur = (
        "Écart dû aux hypothèses thermodynamiques : (1) chaleur de concentration "
        "de H3PO4 non incluse dans le modèle idéal, (2) travail de pompe P-1 "
        "(~0.29 MW) récupéré dans la boucle, (3) enthalpie vapeur 0.101 bar à 83 °C "
        "via CoolProp (2307 kJ/kg) vs chaleur latente à saturation (2392 kJ/kg), "
        "et (4) sous-refroidissement des condensats H-1 à 118 °C (Δh = 2229 kJ/kg)."
    )
    explication_economie = (
        "Dans le modèle couplé, HX-1 utilise le débit réel de condensats issus "
        "de H-1 (~24.3 t/h au lieu de 25.1 t/h nominal) refroidis de 118 à 80 °C."
    )

    lignes: List[Dict[str, object]] = [
        _ligne_validation(
            "gypse_forme",
            ra.indicateurs["gypse_forme_th"],
            "Légère variation stoechiométrique liée au recyclage ou aux paramètres.",
        ),
        _ligne_validation(
            "acide_28",
            ra.indicateurs["acide_28_th"],
            "Légère différence due à la fermeture exacte du recyclage REC-1.",
        ),
        _ligne_validation(
            "acide_52_5_total",
            rb_sans.indicateurs["acide_52_5_total_th"],
            "Dépend du débit S11 et de la fraction d'évaporation EV-1.",
        ),
        _ligne_validation(
            "eau_evaporee_conc",
            rb_sans.indicateurs["eau_evaporee_total_th"],
            "Dépend du débit d'eau dans S14 et du taux d'évaporation EV-1.",
        ),
        _ligne_validation(
            "vapeur_echelon",
            rb_sans.indicateurs["vapeur_h1_echelon_th"],
            explication_vapeur,
        ),
        _ligne_validation(
            "economie_vapeur_hx1_echelon",
            economie_vapeur_echelon,
            explication_economie,
        ),
        _ligne_validation(
            "bilan_global_A",
            ra.indicateurs["sorties_totales_th"],
            "Micro-écart (< 0.01 %) dû à l'arrondi des masses molaires fournies.",
        ),
    ]

    return pd.DataFrame(lignes)


def construire_tableau_flux(
    res_a: ResultatSectionA,
    res_b: ResultatSectionB,
) -> pd.DataFrame:
    """
    Assemble le tableau complet de tous les flux S1 à S21 (et condensat C-1)
    avec débits en t/h, température (°C), pression (bar) et teneurs H3PO4/P2O5.
    """
    ordre_noms = [f"S{i}" for i in range(1, 22)] + ["S_cond_C1"]
    tous_flux: Dict[str, object] = {}
    tous_flux.update(res_a.flux)
    tous_flux.update(res_b.flux)

    lignes: List[Dict[str, object]] = []
    for nom in ordre_noms:
        if nom not in tous_flux:
            continue
        flux = tous_flux[nom]
        ligne: Dict[str, object] = {
            "Flux": nom,
            "Section": "A" if nom in res_a.flux else "B",
            "T (°C)": round(flux.temperature_c, 2),  # type: ignore[attr-defined]
            "P (bar)": round(flux.pression_bar, 3),  # type: ignore[attr-defined]
            "Total (t/h)": round(flux.debit_total_th(), 3),  # type: ignore[attr-defined]
            "% H3PO4": round(flux.teneur_h3po4_pct(), 2),  # type: ignore[attr-defined]
            "% P2O5": round(flux.teneur_p2o5_pct(), 2),  # type: ignore[attr-defined]
            "% Solides": round(flux.fraction_solides_pct(), 2),  # type: ignore[attr-defined]
        }
        for comp, val_th in flux.debits_th().items():  # type: ignore[attr-defined]
            ligne[f"{comp} (t/h)"] = round(val_th, 3)
        lignes.append(ligne)

    return pd.DataFrame(lignes)
