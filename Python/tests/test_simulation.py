"""
Suite de tests pytest pour le simulateur d'unité d'acide phosphorique (base PMP) :
1. Bilan matière de chaque bloc unitaire (Sections A et B).
2. Convergence des boucles de recyclage par Wegstein (< 1e-6).
3. Correspondance des bilans matière avec les valeurs attendues à 1 % près.
4. Cohérence énergétique (CoolProp, réacteur R-1, HX-1, H-1, C-1) et validation.
"""

from dataclasses import replace

import pytest

from data import (
    ATTENDUS_FLUX_A,
    ATTENDUS_SECTION_B,
    COMPOSES,
    KG_PAR_TONNE,
    ParametresSectionA,
    ParametresSectionB,
    ParametresSolveur,
    VALEURS_ATTENDUES,
)
from flowsheet_A import ResultatSectionA, executer_section_A
from flowsheet_B import ResultatSectionB, executer_section_B
from validation import construire_tableau_flux, construire_tableau_validation


TOLERANCE_MASSE_BLOC_KGH: float = 5.0  # Tolérance incluant l'arrondi des masses molaires (< 0.001 %)
TOLERANCE_PCT_ATTENDU: float = 1.0


@pytest.fixture(scope="module")
def resultats_nominaux() -> tuple[ResultatSectionA, ResultatSectionB, ResultatSectionB]:
    """Exécute les cas nominaux Section A et Section B (sans et avec HX-1)."""
    res_a = executer_section_A()
    res_b_sans_hx1 = executer_section_B(
        res_a.flux["S11"], ParametresSectionB(activer_hx1=False)
    )
    res_b_avec_hx1 = executer_section_B(
        res_a.flux["S11"], ParametresSectionB(activer_hx1=True)
    )
    return res_a, res_b_sans_hx1, res_b_avec_hx1


# ---------------------------------------------------------------------------
# 1. Bilans matière de chaque bloc
# ---------------------------------------------------------------------------


def test_bilan_matiere_blocs_section_A(
    resultats_nominaux: tuple[ResultatSectionA, ResultatSectionB, ResultatSectionB],
) -> None:
    """Vérifie la conservation de la masse totale dans chaque bloc de la Section A."""
    res_a, _, _ = resultats_nominaux
    f = res_a.flux

    # MIX-1 : S1 + S2 + S13 = S3
    assert f["S3"].debit_total_kgh() == pytest.approx(
        f["S1"].debit_total_kgh() + f["S2"].debit_total_kgh() + f["S13"].debit_total_kgh(),
        abs=1e-6,
    )

    # R-1 : S3 = S4 (à l'arrondi des masses molaires près, ~4.4 kg/h sur 1 050 000 kg/h)
    assert f["S4"].debit_total_kgh() == pytest.approx(
        f["S3"].debit_total_kgh(), abs=TOLERANCE_MASSE_BLOC_KGH
    )

    # FC-1 : S4 = S5 + S6 (espèce par espèce)
    for comp in COMPOSES:
        assert f["S4"].debits_kgh[comp] == pytest.approx(
            f["S5"].debits_kgh[comp] + f["S6"].debits_kgh[comp], abs=1e-6
        )

    # MIX-2 : S5 + S7 = S8 (espèce par espèce)
    for comp in COMPOSES:
        assert f["S8"].debits_kgh[comp] == pytest.approx(
            f["S5"].debits_kgh[comp] + f["S7"].debits_kgh[comp], abs=1e-6
        )

    # SEP-1 : S8 = S9 + S10 (espèce par espèce)
    for comp in COMPOSES:
        assert f["S8"].debits_kgh[comp] == pytest.approx(
            f["S9"].debits_kgh[comp] + f["S10"].debits_kgh[comp], abs=1e-6
        )

    # SEP-2 : S10 = S11 + S12 (espèce par espèce)
    for comp in COMPOSES:
        assert f["S10"].debits_kgh[comp] == pytest.approx(
            f["S11"].debits_kgh[comp] + f["S12"].debits_kgh[comp], abs=1e-6
        )

    # Bilan global Section A : S1 + S2 + S7 ≈ S6 + S9 + S11
    assert res_a.indicateurs["entrees_totales_th"] == pytest.approx(
        res_a.indicateurs["sorties_totales_th"], abs=TOLERANCE_MASSE_BLOC_KGH / KG_PAR_TONNE
    )


def test_bilan_matiere_blocs_section_B(
    resultats_nominaux: tuple[ResultatSectionA, ResultatSectionB, ResultatSectionB],
) -> None:
    """Vérifie la conservation de la masse dans chaque équipement de la Section B."""
    res_a, res_b, _ = resultats_nominaux
    fa = res_a.flux
    fb = res_b.flux
    nb = float(ParametresSectionB().nb_echelons)

    # Division S14 = S11 / 4
    assert fb["S14"].debit_total_kgh() == pytest.approx(
        fa["S11"].debit_total_kgh() / nb, abs=1e-6
    )

    # HX-1 : conservation de la masse S14 = S15
    assert fb["S15"].debit_total_kgh() == pytest.approx(fb["S14"].debit_total_kgh(), abs=1e-6)

    # MIX-3 : S15 + S21 = S16
    for comp in COMPOSES:
        assert fb["S16"].debits_kgh[comp] == pytest.approx(
            fb["S15"].debits_kgh[comp] + fb["S21"].debits_kgh[comp], abs=1e-6
        )

    # EV-1 + Splitter : S16 = S17 + S18 + S19
    for comp in COMPOSES:
        assert fb["S16"].debits_kgh[comp] == pytest.approx(
            fb["S17"].debits_kgh[comp] + fb["S18"].debits_kgh[comp] + fb["S19"].debits_kgh[comp],
            abs=1e-5,
        )

    # P-1 et H-1 : S18 = S20 = S21
    assert fb["S20"].debit_total_kgh() == pytest.approx(fb["S18"].debit_total_kgh(), abs=1e-6)
    assert fb["S21"].debit_total_kgh() == pytest.approx(fb["S20"].debit_total_kgh(), abs=1e-6)

    # C-1 : S17 = S_cond_C1
    assert fb["S_cond_C1"].debit_total_kgh() == pytest.approx(
        fb["S17"].debit_total_kgh(), abs=1e-6
    )

    # Bilan global Section B : S14 = S17 + S19
    assert fb["S14"].debit_total_kgh() == pytest.approx(
        fb["S17"].debit_total_kgh() + fb["S19"].debit_total_kgh(), abs=1e-5
    )


# ---------------------------------------------------------------------------
# 2. Convergence des boucles de recyclage (Wegstein)
# ---------------------------------------------------------------------------


def test_convergence_recyclages(
    resultats_nominaux: tuple[ResultatSectionA, ResultatSectionB, ResultatSectionB],
) -> None:
    """Vérifie la convergence des boucles REC-1 et S21 sous la tolérance 1e-6."""
    res_a, res_b_sans, res_b_avec = resultats_nominaux
    tol = ParametresSolveur().tolerance_relative

    for res in (res_a, res_b_sans, res_b_avec):
        assert res.a_converge is True
        assert len(res.historique_convergence) >= 1
        assert res.historique_convergence[-1]["erreur_rel"] < tol

    # Égalité S13 == S12 à la convergence
    for comp in COMPOSES:
        assert res_a.flux["S13"].debits_kgh[comp] == pytest.approx(
            res_a.flux["S12"].debits_kgh[comp], rel=tol, abs=1e-4
        )

    # Égalité S21 == S18 à la convergence
    for comp in COMPOSES:
        assert res_b_sans.flux["S21"].debits_kgh[comp] == pytest.approx(
            res_b_sans.flux["S18"].debits_kgh[comp], rel=tol, abs=1e-3
        )


# ---------------------------------------------------------------------------
# 3. Correspondance à 1 % près avec les valeurs attendues
# ---------------------------------------------------------------------------


def _assert_ecart_inferieur_1_pct(calcule: float, attendu: float, nom: str) -> None:
    """Vérifie que l'écart relatif |calculé - attendu| / attendu est < 1 %."""
    ecart_pct = abs(calcule - attendu) / attendu * 100.0
    assert ecart_pct < TOLERANCE_PCT_ATTENDU, (
        f"{nom} : calculé={calcule:.4f}, attendu={attendu:.4f}, écart={ecart_pct:.3f}%"
    )


def test_valeurs_attendues_section_A_1_pct(
    resultats_nominaux: tuple[ResultatSectionA, ResultatSectionB, ResultatSectionB],
) -> None:
    """Vérifie tous les flux et compositions attendus de la Section A à 1 % près."""
    res_a, _, _ = resultats_nominaux
    f = res_a.flux

    _assert_ecart_inferieur_1_pct(f["S3"].debit_total_th(), ATTENDUS_FLUX_A["S3_total_th"], "S3")
    _assert_ecart_inferieur_1_pct(f["S4"].debit_total_th(), ATTENDUS_FLUX_A["S4_total_th"], "S4")
    _assert_ecart_inferieur_1_pct(
        f["S4"].debits_th()["CaSO4·2H2O"], ATTENDUS_FLUX_A["S4_gypse_th"], "S4 gypse"
    )
    _assert_ecart_inferieur_1_pct(
        f["S4"].debits_th()["H3PO4"], ATTENDUS_FLUX_A["S4_H3PO4_th"], "S4 H3PO4"
    )
    _assert_ecart_inferieur_1_pct(
        f["S4"].debits_th()["H2O"], ATTENDUS_FLUX_A["S4_H2O_th"], "S4 H2O"
    )
    _assert_ecart_inferieur_1_pct(
        f["S4"].debits_th()["Ca3(PO4)2"], ATTENDUS_FLUX_A["S4_Ca3PO42_th"], "S4 Ca3(PO4)2"
    )
    _assert_ecart_inferieur_1_pct(
        f["S4"].debits_th()["SiO2"], ATTENDUS_FLUX_A["S4_SiO2_th"], "S4 SiO2"
    )
    _assert_ecart_inferieur_1_pct(
        f["S4"].debits_th()["CO2"], ATTENDUS_FLUX_A["S4_CO2_th"], "S4 CO2"
    )
    _assert_ecart_inferieur_1_pct(f["S5"].debit_total_th(), ATTENDUS_FLUX_A["S5_total_th"], "S5")
    _assert_ecart_inferieur_1_pct(
        f["S5"].debit_solides_kgh() / KG_PAR_TONNE,
        ATTENDUS_FLUX_A["S5_solides_th"],
        "S5 solides",
    )
    _assert_ecart_inferieur_1_pct(f["S6"].debit_total_th(), ATTENDUS_FLUX_A["S6_total_th"], "S6")
    _assert_ecart_inferieur_1_pct(f["S9"].debit_total_th(), ATTENDUS_FLUX_A["S9_total_th"], "S9")
    _assert_ecart_inferieur_1_pct(f["S10"].debit_total_th(), ATTENDUS_FLUX_A["S10_total_th"], "S10")
    _assert_ecart_inferieur_1_pct(f["S11"].debit_total_th(), ATTENDUS_FLUX_A["S11_total_th"], "S11")
    _assert_ecart_inferieur_1_pct(
        f["S11"].teneur_h3po4_pct(), ATTENDUS_FLUX_A["S11_pct_H3PO4"], "S11 %H3PO4"
    )
    _assert_ecart_inferieur_1_pct(
        f["S11"].teneur_p2o5_pct(), ATTENDUS_FLUX_A["S11_pct_P2O5"], "S11 %P2O5"
    )
    _assert_ecart_inferieur_1_pct(f["S12"].debit_total_th(), ATTENDUS_FLUX_A["S12_total_th"], "S12")
    _assert_ecart_inferieur_1_pct(
        res_a.indicateurs["sorties_totales_th"],
        float(VALEURS_ATTENDUES["bilan_global_A"]["attendu"]),
        "Bilan global A",
    )


def test_valeurs_attendues_section_B_1_pct(
    resultats_nominaux: tuple[ResultatSectionA, ResultatSectionB, ResultatSectionB],
) -> None:
    """Vérifie les bilans matière attendus de la Section B (S14, S17, S19, P2O5) à 1 % près."""
    _, res_b_sans, _ = resultats_nominaux
    fb = res_b_sans.flux

    _assert_ecart_inferieur_1_pct(fb["S14"].debit_total_th(), ATTENDUS_SECTION_B["S14_total_th"], "S14")
    _assert_ecart_inferieur_1_pct(fb["S17"].debit_total_th(), ATTENDUS_SECTION_B["S17_total_th"], "S17")
    _assert_ecart_inferieur_1_pct(fb["S19"].debit_total_th(), ATTENDUS_SECTION_B["S19_total_th"], "S19")
    _assert_ecart_inferieur_1_pct(
        fb["S19"].teneur_h3po4_pct(), ATTENDUS_SECTION_B["S19_pct_H3PO4"], "S19 %H3PO4"
    )
    _assert_ecart_inferieur_1_pct(
        fb["S19"].teneur_p2o5_pct(), ATTENDUS_SECTION_B["S19_pct_P2O5"], "S19 %P2O5"
    )
    _assert_ecart_inferieur_1_pct(
        res_b_sans.indicateurs["acide_52_5_total_th"],
        float(VALEURS_ATTENDUES["acide_52_5_total"]["attendu"]),
        "Acide 52.5% total",
    )
    _assert_ecart_inferieur_1_pct(
        res_b_sans.indicateurs["eau_evaporee_total_th"],
        float(VALEURS_ATTENDUES["eau_evaporee_conc"]["attendu"]),
        "Eau évaporée total",
    )


# ---------------------------------------------------------------------------
# 4. Cohérence énergétique, cas limite réactif limitant et tableaux validation
# ---------------------------------------------------------------------------


def test_coherence_energetique_et_hx1(
    resultats_nominaux: tuple[ResultatSectionA, ResultatSectionB, ResultatSectionB],
) -> None:
    """Vérifie l'exothermicité de R-1, l'effet de HX-1 et le bilan de C-1."""
    res_a, res_b_sans, res_b_avec = resultats_nominaux

    # R-1 exothermique
    assert float(res_a.infos_reacteur["q_rxn_mw"]) < 0.0

    # HX-1 activé augmente T(S15) autour de 76-77 °C et réduit la vapeur H-1
    assert res_b_sans.indicateurs["q_hx1_mw"] == 0.0
    assert res_b_avec.indicateurs["q_hx1_mw"] > 1.0
    assert 74.0 < res_b_avec.indicateurs["t_s15_c"] < 79.0
    assert (
        res_b_avec.indicateurs["vapeur_h1_echelon_th"]
        < res_b_sans.indicateurs["vapeur_h1_echelon_th"]
    )
    economie = (
        res_b_sans.indicateurs["vapeur_h1_echelon_th"]
        - res_b_avec.indicateurs["vapeur_h1_echelon_th"]
    )
    assert 1.5 < economie < 2.2

    # Condenseur C-1 autour de 16 MW et ~1450 t/h d'eau de mer
    assert 15.0 < res_b_sans.indicateurs["q_c1_mw"] < 17.5
    assert 1350.0 < res_b_sans.indicateurs["eau_mer_c1_th"] < 1550.0


def test_reactif_limitant_h2so4_faible() -> None:
    """Vérifie qu'un déficit en H2SO4 ne génère aucun débit négatif (réactif limitant)."""
    params_deficit = ParametresSectionA(debit_h2so4_s2_th=90.0)
    res = executer_section_A(params_deficit)
    assert res.a_converge is True
    assert res.infos_reacteur["limitant_r1"] == "H2SO4"
    for flux in res.flux.values():
        for val in flux.debits_kgh.values():
            assert val >= 0.0


def test_tableaux_validation_et_flux(
    resultats_nominaux: tuple[ResultatSectionA, ResultatSectionB, ResultatSectionB],
) -> None:
    """Vérifie la structure des DataFrames de validation et des flux S1 à S21."""
    res_a, res_b_sans, res_b_avec = resultats_nominaux
    df_val = construire_tableau_validation(res_a, res_b_sans, res_b_avec)
    assert list(df_val.columns) == [
        "indicateur",
        "valeur calculée",
        "valeur attendue",
        "unité",
        "écart (%)",
        "statut",
        "repère PMP",
        "explication",
    ]
    assert len(df_val) == len(VALEURS_ATTENDUES)
    assert set(df_val["statut"]).issubset({"OK", "À EXPLIQUER"})

    df_flux = construire_tableau_flux(res_a, res_b_sans)
    noms_flux = set(df_flux["Flux"])
    for idx in range(1, 22):
        assert f"S{idx}" in noms_flux
