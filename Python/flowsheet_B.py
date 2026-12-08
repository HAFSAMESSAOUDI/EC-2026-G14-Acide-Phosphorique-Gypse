"""
Simulation du flowsheet de la Section B : concentration de l'acide phosphorique
par évaporation sous vide (1 échelon sur 4) avec boucle de circulation fermée,
préchauffeur optionnel HX-1, réchauffeur vapeur H-1 et condenseur C-1.
"""

from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

import numpy as np

from blocks import (
    Flux,
    condenseur_c1,
    diviseur_circulation,
    evaporateur_ev1,
    melangeur,
    pompe_circulation,
    prechauffeur_hx1,
    rechauffeur_h1,
    resoudre_wegstein,
)
from data import (
    COMPOSES,
    KG_PAR_TONNE,
    ParametresSectionB,
    ParametresSolveur,
)


COMPOSES_ACIDE_B: Tuple[str, str, str] = ("H2O", "H2SO4", "H3PO4")


@dataclass
class ResultatSectionB:
    """Résultats complets d'un échelon de concentration (et extrapolés sur N échelons)."""

    flux: Dict[str, Flux]
    infos_hx1: Dict[str, float]
    infos_ev1: Dict[str, float]
    infos_p1: Dict[str, float]
    infos_h1: Dict[str, float]
    infos_c1: Dict[str, float]
    historique_convergence: List[Dict[str, float]]
    a_converge: bool
    indicateurs: Dict[str, float]


def _construire_s14(flux_s11: Flux, params: ParametresSectionB) -> Flux:
    """Divise le produit S11 par `nb_echelons` pour alimenter un échelon (S14)."""
    debits_s14 = {
        comp: flux_s11.debits_kgh[comp] / float(params.nb_echelons)
        for comp in COMPOSES
    }
    return Flux(
        nom="S14",
        debits_kgh=debits_s14,
        temperature_c=params.temperature_s14_c,
        pression_bar=params.pression_s14_bar,
    )


def executer_section_B(
    flux_s11: Flux,
    params: Optional[ParametresSectionB] = None,
    solveur: Optional[ParametresSolveur] = None,
) -> ResultatSectionB:
    """
    Résout un échelon de concentration de la Section B (boucle de circulation S21)
    par substitution successive avec accélération de Wegstein.
    """
    cfg = params if params is not None else ParametresSectionB()
    sol = solveur if solveur is not None else ParametresSolveur()

    s14 = _construire_s14(flux_s11, cfg)

    # Vecteur de déchirement (tear stream) : [H2O, H2SO4, H3PO4 de S21, T21, m_vapeur_H1]
    x_init = np.array(
        [
            cfg.frac_massique_init_s21["H2O"] * cfg.debit_circulation_kgh,
            cfg.frac_massique_init_s21["H2SO4"] * cfg.debit_circulation_kgh,
            cfg.frac_massique_init_s21["H3PO4"] * cfg.debit_circulation_kgh,
            cfg.temperature_circulation_init_c,
            cfg.debit_vapeur_init_kgh,
        ],
        dtype=float,
    )

    def evaluer_boucle(x_tear: np.ndarray) -> Tuple[np.ndarray, Dict[str, object]]:
        debits_s21 = {c: 0.0 for c in COMPOSES}
        for idx_c, comp in enumerate(COMPOSES_ACIDE_B):
            debits_s21[comp] = float(max(0.0, x_tear[idx_c]))

        t21_guess = float(x_tear[3])
        m_vapeur_guess_kgh = float(max(0.0, x_tear[4]))

        s21 = Flux(
            nom="S21",
            debits_kgh=debits_s21,
            temperature_c=t21_guess,
            pression_bar=cfg.pression_ev1_bar + cfg.delta_p_p1_bar,
        )

        # 1. HX-1 : préchauffage optionnel de S14 -> S15 avec les condensats de H-1
        debit_cond_hx1 = (
            m_vapeur_guess_kgh
            if cfg.coupler_condensat_h1_hx1
            else cfg.debit_cond_nominal_hx1_kgh
        )
        s15, infos_hx1 = prechauffeur_hx1(
            flux_acide=s14,
            activer=cfg.activer_hx1,
            debit_condensat_kgh=debit_cond_hx1,
            cp_acide_kj_kgk=cfg.cp_acide_dilue_kj_kgk,
            temp_cond_entree_c=cfg.temperature_cond_entree_hx1_c,
            temp_cond_sortie_c=cfg.temperature_cond_sortie_hx1_c,
            pression_cond_bar=cfg.pression_cond_hx1_bar,
            nom_sortie="S15",
        )

        # 2. MIX-3 : S16 = S15 + S21
        s16 = melangeur(
            nom_sortie="S16",
            flux_entrees=[s15, s21],
            cp_par_flux=[cfg.cp_acide_dilue_kj_kgk, cfg.cp_acide_conc_kj_kgk],
            pression_sortie_bar=s21.pression_bar,
        )

        # 3. EV-1 : évaporation de fraction_evap_eau_ev1 de l'eau de S14
        m_evap_kgh = cfg.fraction_evap_eau_ev1 * s14.debits_kgh["H2O"]
        s17, s_ev_liq, infos_ev1 = evaporateur_ev1(
            flux_entree=s16,
            debit_eau_a_evaporer_kgh=m_evap_kgh,
            pression_ev_bar=cfg.pression_ev1_bar,
            cp_liquide_kj_kgk=cfg.cp_acide_conc_kj_kgk,
            temperature_ref_c=cfg.temperature_ev1_ref_c,
            nom_vapeur="S17",
            nom_liquide="S_ev_liq",
        )

        # 4. Splitter : S18 (circulation) et S19 (produit)
        s18, s19 = diviseur_circulation(
            flux_entree=s_ev_liq,
            debit_circulation_kgh=cfg.debit_circulation_kgh,
            nom_circulation="S18",
            nom_produit="S19",
        )

        # 5. P-1 : pompe de circulation (ΔP = 1 bar)
        s20, infos_p1 = pompe_circulation(
            flux_entree=s18,
            delta_p_bar=cfg.delta_p_p1_bar,
            rendement=cfg.rendement_p1,
            masse_volumique_kgm3=cfg.masse_volumique_acide_conc_kgm3,
            cp_kj_kgk=cfg.cp_acide_conc_kj_kgk,
            nom_sortie="S20",
        )

        # 6. H-1 : réchauffeur vapeur à 3 bar -> sortie à 85.1 °C
        s21_calc, infos_h1 = rechauffeur_h1(
            flux_entree=s20,
            temperature_sortie_c=cfg.temperature_sortie_h1_c,
            cp_kj_kgk=cfg.cp_acide_conc_kj_kgk,
            pression_vapeur_bar=cfg.pression_vapeur_h1_bar,
            temperature_condensat_c=cfg.temperature_condensat_h1_c,
            nom_sortie="S21",
        )

        g_tear = np.array(
            [
                s21_calc.debits_kgh["H2O"],
                s21_calc.debits_kgh["H2SO4"],
                s21_calc.debits_kgh["H3PO4"],
                s21_calc.temperature_c,
                infos_h1["debit_vapeur_kgh"],
            ],
            dtype=float,
        )

        flux_map = {
            "S14": s14,
            "S15": s15,
            "S16": s16,
            "S17": s17,
            "S18": s18,
            "S19": s19,
            "S20": s20,
            "S21": s21,
        }
        return g_tear, {
            "flux": flux_map,
            "infos_hx1": infos_hx1,
            "infos_ev1": infos_ev1,
            "infos_p1": infos_p1,
            "infos_h1": infos_h1,
        }

    x_conv, etat_final, historique, a_converge = resoudre_wegstein(
        fonction_boucle=evaluer_boucle,
        x_init=x_init,
        tolerance_relative=sol.tolerance_relative,
        max_iterations=sol.max_iterations,
        q_min=sol.wegstein_q_min,
        q_max=sol.wegstein_q_max,
        seuil_denom=sol.seuil_denominateur,
        plancher_relatif=sol.plancher_relatif_kgh,
    )

    _, etat_final = evaluer_boucle(x_conv)
    flux_map: Dict[str, Flux] = etat_final["flux"]  # type: ignore[assignment]
    infos_hx1: Dict[str, float] = etat_final["infos_hx1"]  # type: ignore[assignment]
    infos_ev1: Dict[str, float] = etat_final["infos_ev1"]  # type: ignore[assignment]
    infos_p1: Dict[str, float] = etat_final["infos_p1"]  # type: ignore[assignment]
    infos_h1: Dict[str, float] = etat_final["infos_h1"]  # type: ignore[assignment]

    # 7. C-1 : condensation de S17 sous vide à 40 °C par eau de mer
    s_cond_c1, infos_c1 = condenseur_c1(
        flux_vapeur=flux_map["S17"],
        temperature_sortie_c=cfg.temperature_sortie_c1_c,
        delta_t_eau_mer_k=cfg.delta_t_eau_mer_k,
        cp_eau_mer_kj_kgk=cfg.cp_eau_mer_kj_kgk,
        nom_condensat="S_cond_C1",
    )
    flux_map["S_cond_C1"] = s_cond_c1

    s17 = flux_map["S17"]
    s19 = flux_map["S19"]
    nb = float(cfg.nb_echelons)

    entree_b_th = s14.debit_total_th()
    sortie_b_th = s17.debit_total_th() + s19.debit_total_th()

    indicateurs: Dict[str, float] = {
        "entree_echelon_th": entree_b_th,
        "sortie_echelon_th": sortie_b_th,
        "ecart_bilan_echelon_th": entree_b_th - sortie_b_th,
        "acide_52_5_echelon_th": s19.debit_total_th(),
        "acide_52_5_total_th": s19.debit_total_th() * nb,
        "eau_evaporee_echelon_th": s17.debit_total_th(),
        "eau_evaporee_total_th": s17.debit_total_th() * nb,
        "teneur_h3po4_s19_pct": s19.teneur_h3po4_pct(),
        "teneur_p2o5_s19_pct": s19.teneur_p2o5_pct(),
        "t_s15_c": flux_map["S15"].temperature_c,
        "t_ev1_c": infos_ev1["temperature_ev_c"],
        "q_hx1_mw": infos_hx1["q_hx1_mw"],
        "q_h1_mw": infos_h1["q_h1_mw"],
        "vapeur_h1_echelon_th": infos_h1["debit_vapeur_th"],
        "vapeur_h1_total_th": infos_h1["debit_vapeur_th"] * nb,
        "q_c1_mw": infos_c1["q_c1_mw"],
        "eau_mer_c1_th": infos_c1["debit_eau_mer_th"],
        "w_p1_mw": infos_p1["w_p1_mw"],
    }

    return ResultatSectionB(
        flux=flux_map,
        infos_hx1=infos_hx1,
        infos_ev1=infos_ev1,
        infos_p1=infos_p1,
        infos_h1=infos_h1,
        infos_c1=infos_c1,
        historique_convergence=historique,
        a_converge=a_converge,
        indicateurs=indicateurs,
    )
