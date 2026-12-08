"""
Simulation du flowsheet de la Section A : attaque de la roche phosphatée,
cristallisation du gypse, refroidissement flash (FC-1), filtration (SEP-1),
séparation acide/recyclage (SEP-2) et résolution de la boucle REC-1 par Wegstein.
"""

from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

import numpy as np

from blocks import (
    Flux,
    melangeur,
    reacteur_attaque,
    resoudre_wegstein,
    separateur_composants,
)
from data import (
    COMPOSES,
    FLUX_S1_DEFAUT,
    FLUX_S2_DEFAUT,
    FLUX_S7_DEFAUT,
    FLUX_S13_INIT_DEFAUT,
    KG_PAR_TONNE,
    MASSES_MOLAIRES,
    M_P2O5_REF,
    ParametresSectionA,
    ParametresSolveur,
)


@dataclass
class ResultatSectionA:
    """Résultats complets de la simulation de la Section A."""

    flux: Dict[str, Flux]
    infos_reacteur: Dict[str, object]
    historique_convergence: List[Dict[str, float]]
    a_converge: bool
    indicateurs: Dict[str, float]


def _construire_flux_entrees(
    params: ParametresSectionA,
) -> Tuple[Flux, Flux, Flux, Flux]:
    """Construit les flux d'entrée S1, S2, S7 et l'estimation initiale S13."""
    s1 = Flux(
        nom=FLUX_S1_DEFAUT.nom,
        debits_kgh=FLUX_S1_DEFAUT.en_debits_kgh(),
        temperature_c=FLUX_S1_DEFAUT.temperature_c,
        pression_bar=FLUX_S1_DEFAUT.pression_bar,
    )

    debits_s2 = FLUX_S2_DEFAUT.en_debits_kgh()
    debits_s2["H2SO4"] = params.debit_h2so4_s2_th * KG_PAR_TONNE
    debits_s2["H2O"] = params.debit_eau_s2_th * KG_PAR_TONNE
    s2 = Flux(
        nom=FLUX_S2_DEFAUT.nom,
        debits_kgh=debits_s2,
        temperature_c=FLUX_S2_DEFAUT.temperature_c,
        pression_bar=FLUX_S2_DEFAUT.pression_bar,
    )

    debits_s7 = FLUX_S7_DEFAUT.en_debits_kgh()
    debits_s7["H2O"] = params.debit_eau_lavage_s7_th * KG_PAR_TONNE
    s7 = Flux(
        nom=FLUX_S7_DEFAUT.nom,
        debits_kgh=debits_s7,
        temperature_c=FLUX_S7_DEFAUT.temperature_c,
        pression_bar=FLUX_S7_DEFAUT.pression_bar,
    )

    s13_init = Flux(
        nom=FLUX_S13_INIT_DEFAUT.nom,
        debits_kgh=FLUX_S13_INIT_DEFAUT.en_debits_kgh(),
        temperature_c=FLUX_S13_INIT_DEFAUT.temperature_c,
        pression_bar=FLUX_S13_INIT_DEFAUT.pression_bar,
    )
    return s1, s2, s7, s13_init


def executer_section_A(
    params: Optional[ParametresSectionA] = None,
    solveur: Optional[ParametresSolveur] = None,
) -> ResultatSectionA:
    """
    Résout le flowsheet complet de la Section A avec convergence de la boucle
    de recyclage REC-1 (S13 = S12) par accélération de Wegstein.
    """
    cfg = params if params is not None else ParametresSectionA()
    sol = solveur if solveur is not None else ParametresSolveur()

    s1, s2, s7, s13_init = _construire_flux_entrees(cfg)

    def evaluer_boucle(x_s13: np.ndarray) -> Tuple[np.ndarray, Dict[str, object]]:
        s13 = Flux.depuis_vecteur(
            nom="S13",
            vecteur=x_s13,
            temperature_c=cfg.temperature_filtration_c,
            pression_bar=s1.pression_bar,
            composes_cibles=COMPOSES,
        )

        # 1. MIX-1 : S3 = S1 + S2 + S13
        s3 = melangeur("S3", [s1, s2, s13])

        # 2. R-1 : réacteur d'attaque isotherme à 78 °C
        s4, infos_r1 = reacteur_attaque(
            flux_entree=s3,
            conversion_r1=cfg.conversion_r1,
            conversion_r2=cfg.conversion_r2,
            temperature_c=cfg.temperature_r1_c,
            pression_bar=cfg.pression_r1_bar,
            enthalpies_formation_kj_mol=cfg.enthalpies_formation,
            nom_sortie="S4",
        )

        # 3. FC-1 : flash cooler (tête S6 : gaz/vapeur ; pied S5 : bouillie à 75 °C)
        s6, s5 = separateur_composants(
            flux_entree=s4,
            fractions_vers_tete=cfg.frac_fc1_s6,
            nom_tete="S6",
            nom_pied="S5",
            temperature_tete_c=cfg.temperature_fc1_c,
            pression_tete_bar=cfg.pression_fc1_bar,
            temperature_pied_c=cfg.temperature_fc1_c,
            pression_pied_bar=cfg.pression_fc1_bar,
        )

        # 4. MIX-2 : S8 = S5 + S7 (ajout eau de lavage)
        s8 = melangeur("S8", [s5, s7], pression_sortie_bar=s7.pression_bar)

        # 5. SEP-1 : filtre (gâteau S9 et filtrat S10)
        s9, s10 = separateur_composants(
            flux_entree=s8,
            fractions_vers_tete=cfg.frac_sep1_gateau,
            nom_tete="S9",
            nom_pied="S10",
            temperature_tete_c=cfg.temperature_filtration_c,
            temperature_pied_c=cfg.temperature_filtration_c,
        )

        # 6. SEP-2 : séparation filtrat vers produit S11 et recyclage S12
        s11, s12 = separateur_composants(
            flux_entree=s10,
            fractions_vers_tete=cfg.frac_sep2_produit,
            nom_tete="S11",
            nom_pied="S12",
            temperature_tete_c=cfg.temperature_filtration_c,
            temperature_pied_c=cfg.temperature_filtration_c,
        )

        flux_map = {
            "S1": s1,
            "S2": s2,
            "S3": s3,
            "S4": s4,
            "S5": s5,
            "S6": s6,
            "S7": s7,
            "S8": s8,
            "S9": s9,
            "S10": s10,
            "S11": s11,
            "S12": s12,
            "S13": s13,
        }
        return s12.vers_vecteur(COMPOSES), {
            "flux": flux_map,
            "infos_reacteur": infos_r1,
        }

    x_conv, etat_final, historique, a_converge = resoudre_wegstein(
        fonction_boucle=evaluer_boucle,
        x_init=s13_init.vers_vecteur(COMPOSES),
        tolerance_relative=sol.tolerance_relative,
        max_iterations=sol.max_iterations,
        q_min=sol.wegstein_q_min,
        q_max=sol.wegstein_q_max,
        seuil_denom=sol.seuil_denominateur,
        plancher_relatif=sol.plancher_relatif_kgh,
    )

    # Évaluation finale au point convergé exact pour synchroniser S13 et S12
    _, etat_final = evaluer_boucle(x_conv)
    flux_map: Dict[str, Flux] = etat_final["flux"]  # type: ignore[assignment]
    infos_reacteur: Dict[str, object] = etat_final["infos_reacteur"]  # type: ignore[assignment]

    s6 = flux_map["S6"]
    s9 = flux_map["S9"]
    s11 = flux_map["S11"]
    s4 = flux_map["S4"]
    s5 = flux_map["S5"]

    entrees_totales_th = s1.debit_total_th() + s2.debit_total_th() + s7.debit_total_th()
    sorties_totales_th = s6.debit_total_th() + s9.debit_total_th() + s11.debit_total_th()

    # Calcul des pertes en P2O5 dans le gâteau S9 (soluble H3PO4 + roche inattaquée)
    p2o5_entree_s1_th = (
        s1.debits_th()["Ca3(PO4)2"] * M_P2O5_REF / MASSES_MOLAIRES["Ca3(PO4)2"]
    )
    p2o5_produit_s11_th = s11.p2o5_kgh() / KG_PAR_TONNE
    p2o5_soluble_gateau_th = s9.p2o5_kgh() / KG_PAR_TONNE
    p2o5_inattaque_gateau_th = (
        s9.debits_th()["Ca3(PO4)2"] * M_P2O5_REF / MASSES_MOLAIRES["Ca3(PO4)2"]
    )
    p2o5_total_perdu_gateau_th = p2o5_soluble_gateau_th + p2o5_inattaque_gateau_th
    rendement_p2o5_pct = (
        100.0 * p2o5_produit_s11_th / p2o5_entree_s1_th
        if p2o5_entree_s1_th > 0.0
        else 0.0
    )

    indicateurs: Dict[str, float] = {
        "entrees_totales_th": entrees_totales_th,
        "sorties_totales_th": sorties_totales_th,
        "ecart_bilan_global_th": entrees_totales_th - sorties_totales_th,
        "gypse_forme_th": s4.debits_th()["CaSO4·2H2O"],
        "teneur_solides_s5_pct": s5.fraction_solides_pct(),
        "acide_28_th": s11.debit_total_th(),
        "teneur_h3po4_s11_pct": s11.teneur_h3po4_pct(),
        "teneur_p2o5_s11_pct": s11.teneur_p2o5_pct(),
        "p2o5_entree_s1_th": p2o5_entree_s1_th,
        "p2o5_produit_s11_th": p2o5_produit_s11_th,
        "p2o5_soluble_gateau_th": p2o5_soluble_gateau_th,
        "p2o5_inattaque_gateau_th": p2o5_inattaque_gateau_th,
        "p2o5_total_perdu_gateau_th": p2o5_total_perdu_gateau_th,
        "rendement_p2o5_pct": rendement_p2o5_pct,
    }

    return ResultatSectionA(
        flux=flux_map,
        infos_reacteur=infos_reacteur,
        historique_convergence=historique,
        a_converge=a_converge,
        indicateurs=indicateurs,
    )
