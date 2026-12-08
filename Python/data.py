"""
Données de référence, constantes thermodynamiques, flux d'entrée et paramètres
opératoires pour l'unité d'acide phosphorique par voie humide (procédé dihydrate).

Unités internes :
- Débits massiques : kg/h
- Températures : °C
- Pressions : bar (absolus)
- Enthalpies massiques : kJ/kg
- Capacités thermiques : kJ/(kg·K)
- Puissances thermiques : kW (conversion en MW à l'affichage via MW_PAR_KW)
"""

from dataclasses import dataclass, field
from typing import Dict, List, Tuple


# Facteurs de conversion d'unités
KG_PAR_TONNE: float = 1000.0
SECONDES_PAR_HEURE: float = 3600.0
KJ_PAR_MJ: float = 1000.0
KW_PAR_MW: float = 1000.0
KELVIN_OFFSET: float = 273.15
PA_PAR_BAR: float = 1.0e5

# Liste ordonnée des composés chimiques du procédé
COMPOSES: List[str] = [
    "H2O",
    "H2SO4",
    "H3PO4",
    "CO2",
    "Ca3(PO4)2",
    "CaCO3",
    "CaSO4·2H2O",
    "SiO2",
]

# Sous-ensemble des espèces solides (envoyées à 100 % dans le gâteau de filtration)
COMPOSES_SOLIDES: List[str] = [
    "Ca3(PO4)2",
    "CaCO3",
    "CaSO4·2H2O",
    "SiO2",
]

# Masses molaires (kg/kmol)
MASSES_MOLAIRES: Dict[str, float] = {
    "H2O": 18.015,
    "H2SO4": 98.079,
    "H3PO4": 97.995,
    "CO2": 44.01,
    "Ca3(PO4)2": 310.18,
    "CaCO3": 100.09,
    "CaSO4·2H2O": 172.17,
    "SiO2": 60.08,
}

# Enthalpies standard de formation à 25 °C (kJ/mol = MJ/kmol), modifiables
# Références standard NIST/JANAF : espèces en phase condensée/aqueuse sauf CO2(g)
ENTHALPIES_FORMATION_KJ_MOL: Dict[str, float] = {
    "H2O": -285.83,        # liquide
    "H2SO4": -813.99,      # liquide concentré (inclut chaleur de dilution)
    "H3PO4": -1288.34,     # aqueux
    "CO2": -393.51,        # gaz
    "Ca3(PO4)2": -4120.80, # solide
    "CaCO3": -1206.92,     # solide (calcite)
    "CaSO4·2H2O": -2022.63, # solide (gypse)
    "SiO2": -910.70,       # solide inerte
}

# Stoechiométrie des réactions (coefficients < 0 : réactifs, > 0 : produits)
# R1 : Ca3(PO4)2 + 3 H2SO4 + 6 H2O -> 2 H3PO4 + 3 CaSO4·2H2O
STOICHIOMETRIE_R1: Dict[str, float] = {
    "Ca3(PO4)2": -1.0,
    "H2SO4": -3.0,
    "H2O": -6.0,
    "H3PO4": 2.0,
    "CaSO4·2H2O": 3.0,
}

# R2 : CaCO3 + H2SO4 + H2O -> CaSO4·2H2O + CO2
STOICHIOMETRIE_R2: Dict[str, float] = {
    "CaCO3": -1.0,
    "H2SO4": -1.0,
    "H2O": -1.0,
    "CaSO4·2H2O": 1.0,
    "CO2": 1.0,
}

# Facteur massique de conversion H3PO4 -> équivalent P2O5 : M(P2O5) / (2 * M(H3PO4))
M_P2O5_REF: float = 142.0
M_H3PO4_REF: float = 98.0
FACTEUR_P2O5_H3PO4: float = M_P2O5_REF / (2.0 * M_H3PO4_REF)

# Pressions et températures de référence standard
P_ATM_BAR: float = 1.01325
T_REF_C: float = 25.0

# Fractions massiques de séparation par défaut en Section A
FRAC_FC1_S6_DEFAUT: Dict[str, float] = {
    "CO2": 1.0,
    "H2O": 0.1118,
}

FRAC_SEP1_GATEAU_DEFAUT: Dict[str, float] = {
    "Ca3(PO4)2": 1.0,
    "CaCO3": 1.0,
    "CaSO4·2H2O": 1.0,
    "SiO2": 1.0,
    "H3PO4": 0.0305,
    "H2SO4": 0.0278,
    "H2O": 0.1680,
}

FRAC_SEP2_PRODUIT_DEFAUT: Dict[str, float] = {
    "H3PO4": 0.3142,
    "H2SO4": 0.2860,
    "H2O": 0.2441,
}


@dataclass
class FluxConfig:
    """Configuration d'un flux d'entrée ou d'initialisation (t/h converti en kg/h)."""

    nom: str
    temperature_c: float
    pression_bar: float
    debits_th: Dict[str, float]

    def en_debits_kgh(self) -> Dict[str, float]:
        """Retourne le dictionnaire des débits par composé en kg/h."""
        return {
            comp: self.debits_th.get(comp, 0.0) * KG_PAR_TONNE
            for comp in COMPOSES
        }


# Flux d'entrée et d'initialisation de la Section A (valeurs nominales en t/h)
FLUX_S1_DEFAUT = FluxConfig(
    nom="S1",
    temperature_c=25.0,
    pression_bar=P_ATM_BAR,
    debits_th={
        "Ca3(PO4)2": 142.6,
        "CaCO3": 34.1,
        "SiO2": 34.0,
        "H2O": 122.3,
    },
)

FLUX_S2_DEFAUT = FluxConfig(
    nom="S2",
    temperature_c=60.0,
    pression_bar=P_ATM_BAR,
    debits_th={
        "H2SO4": 164.0,
        "H2O": 2.5,
    },
)

FLUX_S7_DEFAUT = FluxConfig(
    nom="S7",
    temperature_c=60.0,
    pression_bar=P_ATM_BAR,
    debits_th={
        "H2O": 200.4,
    },
)

FLUX_S13_INIT_DEFAUT = FluxConfig(
    nom="S13",
    temperature_c=65.0,
    pression_bar=P_ATM_BAR,
    debits_th={
        "H3PO4": 169.8,
        "H2SO4": 5.0,
        "H2O": 376.0,
    },
)


@dataclass
class ParametresSectionA:
    """Paramètres opératoires modifiables de la Section A (attaque et filtration)."""

    conversion_r1: float = 0.95
    conversion_r2: float = 1.00
    debit_h2so4_s2_th: float = 164.0
    debit_eau_s2_th: float = 2.5
    debit_eau_lavage_s7_th: float = 200.4
    temperature_r1_c: float = 78.0
    pression_r1_bar: float = P_ATM_BAR
    temperature_fc1_c: float = 75.0
    pression_fc1_bar: float = 0.38
    temperature_filtration_c: float = 65.0
    frac_fc1_s6: Dict[str, float] = field(default_factory=lambda: dict(FRAC_FC1_S6_DEFAUT))
    frac_sep1_gateau: Dict[str, float] = field(default_factory=lambda: dict(FRAC_SEP1_GATEAU_DEFAUT))
    frac_sep2_produit: Dict[str, float] = field(default_factory=lambda: dict(FRAC_SEP2_PRODUIT_DEFAUT))
    enthalpies_formation: Dict[str, float] = field(
        default_factory=lambda: dict(ENTHALPIES_FORMATION_KJ_MOL)
    )


@dataclass
class ParametresSectionB:
    """Paramètres opératoires modifiables de la Section B (concentration, 1 échelon)."""

    nb_echelons: int = 4
    activer_hx1: bool = False
    temperature_s14_c: float = 50.0
    pression_s14_bar: float = P_ATM_BAR

    # Préchauffeur HX-1 (condensats de H-1)
    temperature_cond_entree_hx1_c: float = 118.0
    temperature_cond_sortie_hx1_c: float = 80.0
    pression_cond_hx1_bar: float = 3.0
    debit_cond_nominal_hx1_kgh: float = 25100.0
    coupler_condensat_h1_hx1: bool = True

    # Boucle de circulation, évaporateur EV-1, pompe P-1 et réchauffeur H-1
    debit_circulation_kgh: float = 13133.0 * KG_PAR_TONNE
    temperature_circulation_init_c: float = 85.1
    fraction_evap_eau_ev1: float = 0.773
    temperature_ev1_ref_c: float = 83.0
    pression_ev1_bar: float = 0.101
    delta_p_p1_bar: float = 1.0
    rendement_p1: float = 0.75
    masse_volumique_acide_conc_kgm3: float = 1650.0
    temperature_sortie_h1_c: float = 85.1
    cp_acide_conc_kj_kgk: float = 2.2
    cp_acide_dilue_kj_kgk: float = 2.95
    pression_vapeur_h1_bar: float = 3.0
    temperature_condensat_h1_c: float = 118.0

    # Condenseur C-1
    temperature_sortie_c1_c: float = 40.0
    delta_t_eau_mer_k: float = 10.0
    cp_eau_mer_kj_kgk: float = 4.0

    # Initialisation du flux de circulation S21
    frac_massique_init_s21: Dict[str, float] = field(
        default_factory=lambda: {"H2O": 0.257, "H2SO4": 0.019, "H3PO4": 0.724}
    )
    debit_vapeur_init_kgh: float = 25100.0


@dataclass
class ParametresSolveur:
    """Paramètres numériques de convergence des boucles de recyclage (Wegstein)."""

    tolerance_relative: float = 1.0e-6
    max_iterations: int = 100
    wegstein_q_min: float = -1000.0
    wegstein_q_max: float = 0.5
    seuil_denominateur: float = 1.0e-12
    plancher_relatif_kgh: float = 1.0


# Valeurs attendues et repères PMP pour validation.py et tests/
VALEURS_ATTENDUES: Dict[str, Dict[str, object]] = {
    "gypse_forme": {
        "indicateur": "Gypse formé (S4, Section A)",
        "attendu": 284.2,
        "unite": "t/h",
        "repere_pmp": "281 t/h",
    },
    "acide_28": {
        "indicateur": "Acide 28 % P2O5 (S11, Section A)",
        "attendu": 201.2,
        "unite": "t/h",
        "repere_pmp": "≈ 201.2 t/h (38.7 % H3PO4)",
    },
    "acide_52_5_total": {
        "indicateur": "Acide 52.5 % P2O5 total (4 échelons, S19×4)",
        "attendu": 107.4,
        "unite": "t/h",
        "repere_pmp": "105.8 à 110.3 t/h",
    },
    "eau_evaporee_conc": {
        "indicateur": "Eau évaporée concentration (4 échelons, S17×4)",
        "attendu": 93.8,
        "unite": "t/h",
        "repere_pmp": "91.3 t/h",
    },
    "vapeur_echelon": {
        "indicateur": "Vapeur de chauffe H-1 par échelon (sans HX-1)",
        "attendu": 26.9,
        "unite": "t/h",
        "repere_pmp": "28 à 31 t/h",
    },
    "economie_vapeur_hx1_echelon": {
        "indicateur": "Économie vapeur avec HX-1 (par échelon)",
        "attendu": 1.8,
        "unite": "t/h",
        "repere_pmp": "≈ 1.8 t/h/échelon (≈ 7 t/h total)",
    },
    "bilan_global_A": {
        "indicateur": "Bilan global Section A (sorties S6+S9+S11)",
        "attendu": 699.9,
        "unite": "t/h",
        "repere_pmp": "Entrées S1+S2+S7 = 699.9 t/h",
    },
}

# Valeurs attendues détaillées des flux pour la validation et les tests
ATTENDUS_FLUX_A: Dict[str, float] = {
    "S3_total_th": 1050.3,
    "S4_total_th": 1050.0,
    "S4_gypse_th": 284.2,
    "S4_H3PO4_th": 255.4,
    "S4_H2SO4_th": 7.2,
    "S4_H2O_th": 447.4,
    "S4_Ca3PO42_th": 7.1,
    "S4_SiO2_th": 34.0,
    "S4_CO2_th": 15.0,
    "S5_total_th": 985.1,
    "S5_solides_th": 325.3,
    "S6_total_th": 65.0,
    "S6_H2O_th": 50.0,
    "S6_CO2_th": 15.0,
    "S9_total_th": 433.7,
    "S9_H3PO4_th": 7.8,
    "S9_H2SO4_th": 0.2,
    "S9_H2O_th": 100.4,
    "S10_total_th": 752.0,
    "S10_H3PO4_th": 247.6,
    "S10_H2SO4_th": 7.0,
    "S10_H2O_th": 497.4,
    "S11_total_th": 201.2,
    "S11_H3PO4_th": 77.8,
    "S11_H2SO4_th": 2.0,
    "S11_H2O_th": 121.4,
    "S11_pct_H3PO4": 38.7,
    "S11_pct_P2O5": 28.0,
    "S12_total_th": 550.8,
}

ATTENDUS_SECTION_B: Dict[str, float] = {
    "S14_total_th": 50.3,
    "S15_T_hx1_C": 77.0,
    "Q_HX1_MW": 1.1,
    "S17_total_th": 23.45,
    "S19_total_th": 26.85,
    "S19_pct_H3PO4": 72.4,
    "S19_pct_P2O5": 52.5,
    "Q_H1_sans_HX1_MW": 17.0,
    "m_vap_sans_HX1_th": 26.9,
    "Q_H1_avec_HX1_MW": 15.9,
    "m_vap_avec_HX1_th": 25.1,
    "Q_C1_MW": 16.0,
    "m_eau_mer_C1_th": 1450.0,
}

# Tolérance de validation (%) pour le statut OK
SEUIL_VALIDATION_PCT: float = 1.0

# Bornes par défaut de l'analyse de sensibilité (min, max, nb_points)
SENSIBILITE_CONFIG: Dict[str, Tuple[float, float, int]] = {
    "conversion_r1_pct": (85.0, 99.0, 15),
    "debit_h2so4_th": (130.0, 190.0, 15),
    "debit_eau_lavage_th": (140.0, 260.0, 15),
}

