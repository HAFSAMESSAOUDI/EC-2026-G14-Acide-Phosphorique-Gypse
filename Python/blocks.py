"""
Modèles d'équipements unitaires, structure de flux, utilitaires thermodynamiques
CoolProp et solveur de boucle de recyclage par accélération de Wegstein.

Unités internes : kg/h, °C, bar, kJ/kg, kJ/(kg·K), kW.
"""

from dataclasses import dataclass, field
from typing import Callable, Dict, List, Optional, Sequence, Tuple

try:
    import CoolProp.CoolProp as CP
except (ImportError, OSError):
    CP = None
    from iapws import IAPWS97
import numpy as np

from data import (
    COMPOSES,
    COMPOSES_SOLIDES,
    FACTEUR_P2O5_H3PO4,
    KELVIN_OFFSET,
    KG_PAR_TONNE,
    KJ_PAR_MJ,
    KW_PAR_MW,
    MASSES_MOLAIRES,
    PA_PAR_BAR,
    P_ATM_BAR,
    SECONDES_PAR_HEURE,
    STOICHIOMETRIE_R1,
    STOICHIOMETRIE_R2,
)


@dataclass
class Flux:
    """Représentation d'un courant matière et thermodynamique du procédé."""

    nom: str
    debits_kgh: Dict[str, float] = field(default_factory=dict)
    temperature_c: float = 25.0
    pression_bar: float = P_ATM_BAR

    def __post_init__(self) -> None:
        """Assure la présence de tous les composés définis dans data.COMPOSES."""
        complet: Dict[str, float] = {}
        for comp in COMPOSES:
            complet[comp] = float(self.debits_kgh.get(comp, 0.0))
        self.debits_kgh = complet

    def debit_total_kgh(self) -> float:
        """Débit massique total du flux en kg/h."""
        return float(sum(self.debits_kgh.values()))

    def debit_total_th(self) -> float:
        """Débit massique total du flux en t/h."""
        return self.debit_total_kgh() / KG_PAR_TONNE

    def debits_th(self) -> Dict[str, float]:
        """Débits massiques par composé en t/h."""
        return {comp: val / KG_PAR_TONNE for comp, val in self.debits_kgh.items()}

    def debit_solides_kgh(self) -> float:
        """Débit massique total des phases solides en kg/h."""
        return float(sum(self.debits_kgh[c] for c in COMPOSES_SOLIDES))

    def fraction_solides_pct(self) -> float:
        """Pourcentage massique de solides dans le flux (%)."""
        tot = self.debit_total_kgh()
        return 100.0 * self.debit_solides_kgh() / tot if tot > 0.0 else 0.0

    def teneur_h3po4_pct(self) -> float:
        """Pourcentage massique en H3PO4 dans le flux (%)."""
        tot = self.debit_total_kgh()
        return 100.0 * self.debits_kgh["H3PO4"] / tot if tot > 0.0 else 0.0

    def p2o5_kgh(self) -> float:
        """Débit équivalent P2O5 du flux en kg/h."""
        return self.debits_kgh["H3PO4"] * FACTEUR_P2O5_H3PO4

    def teneur_p2o5_pct(self) -> float:
        """Pourcentage massique équivalent P2O5 dans le flux (%)."""
        tot = self.debit_total_kgh()
        return 100.0 * self.p2o5_kgh() / tot if tot > 0.0 else 0.0

    def copier(self, nouveau_nom: Optional[str] = None) -> "Flux":
        """Retourne une copie indépendante du flux."""
        return Flux(
            nom=nouveau_nom if nouveau_nom is not None else self.nom,
            debits_kgh=dict(self.debits_kgh),
            temperature_c=self.temperature_c,
            pression_bar=self.pression_bar,
        )

    def vers_vecteur(self, composes_cibles: Sequence[str] = COMPOSES) -> np.ndarray:
        """Convertit les débits du flux en vecteur numpy (kg/h)."""
        return np.array([self.debits_kgh[c] for c in composes_cibles], dtype=float)

    @classmethod
    def depuis_vecteur(
        cls,
        nom: str,
        vecteur: np.ndarray,
        temperature_c: float,
        pression_bar: float,
        composes_cibles: Sequence[str] = COMPOSES,
    ) -> "Flux":
        """Construit un Flux à partir d'un vecteur numpy de débits (kg/h)."""
        debits = {c: 0.0 for c in COMPOSES}
        for c, val in zip(composes_cibles, vecteur):
            debits[c] = float(max(val, 0.0))
        return cls(
            nom=nom,
            debits_kgh=debits,
            temperature_c=float(temperature_c),
            pression_bar=float(pression_bar),
        )


# ---------------------------------------------------------------------------
# Utilitaires thermodynamiques CoolProp pour l'eau et la vapeur d'eau
# ---------------------------------------------------------------------------


def enthalpie_eau_liquide_kj_kg(temperature_c: float, pression_bar: float) -> float:
    """Enthalpie massique de l'eau liquide (kJ/kg) via CoolProp (ou IAPWS97) à (T, P)."""
    t_k = temperature_c + KELVIN_OFFSET
    if CP is not None:
        p_pa = pression_bar * PA_PAR_BAR
        t_sat_k = CP.PropsSI("T", "P", p_pa, "Q", 0, "Water")
        if t_k >= t_sat_k:
            # Si T >= T_sat à cette pression, renvoie l'état liquide saturé à T
            return float(CP.PropsSI("H", "T", t_k, "Q", 0, "Water")) / KJ_PAR_MJ
        return float(CP.PropsSI("H", "P", p_pa, "T", t_k, "Water")) / KJ_PAR_MJ
    p_mpa = pression_bar * 0.1
    t_sat_k = float(IAPWS97(P=p_mpa, x=0).T)
    if t_k >= t_sat_k:
        return float(IAPWS97(T=t_k, x=0).h)
    return float(IAPWS97(P=p_mpa, T=t_k).h)


def enthalpie_vapeur_eau_kj_kg(temperature_c: float, pression_bar: float) -> float:
    """Enthalpie massique de la vapeur d'eau (kJ/kg) via CoolProp (ou IAPWS97) à (T, P)."""
    t_k = temperature_c + KELVIN_OFFSET
    if CP is not None:
        p_pa = pression_bar * PA_PAR_BAR
        t_sat_k = CP.PropsSI("T", "P", p_pa, "Q", 1, "Water")
        if t_k <= t_sat_k:
            return float(CP.PropsSI("H", "P", p_pa, "Q", 1, "Water")) / KJ_PAR_MJ
        return float(CP.PropsSI("H", "P", p_pa, "T", t_k, "Water")) / KJ_PAR_MJ
    p_mpa = pression_bar * 0.1
    t_sat_k = float(IAPWS97(P=p_mpa, x=1).T)
    if t_k <= t_sat_k:
        return float(IAPWS97(P=p_mpa, x=1).h)
    return float(IAPWS97(P=p_mpa, T=t_k).h)


def enthalpie_vapeur_saturee_kj_kg(pression_bar: float) -> float:
    """Enthalpie massique de la vapeur saturée (Q=1) à P (kJ/kg) via CoolProp (ou IAPWS97)."""
    if CP is not None:
        p_pa = pression_bar * PA_PAR_BAR
        return float(CP.PropsSI("H", "P", p_pa, "Q", 1, "Water")) / KJ_PAR_MJ
    return float(IAPWS97(P=pression_bar * 0.1, x=1).h)


def enthalpie_liquide_sature_kj_kg(pression_bar: float) -> float:
    """Enthalpie massique du liquide saturé (Q=0) à P (kJ/kg) via CoolProp (ou IAPWS97)."""
    if CP is not None:
        p_pa = pression_bar * PA_PAR_BAR
        return float(CP.PropsSI("H", "P", p_pa, "Q", 0, "Water")) / KJ_PAR_MJ
    return float(IAPWS97(P=pression_bar * 0.1, x=0).h)


def temperature_saturation_eau_c(pression_bar: float) -> float:
    """Température de saturation de l'eau (°C) à P (bar) via CoolProp (ou IAPWS97)."""
    if CP is not None:
        p_pa = pression_bar * PA_PAR_BAR
        return float(CP.PropsSI("T", "P", p_pa, "Q", 0, "Water")) - KELVIN_OFFSET
    return float(IAPWS97(P=pression_bar * 0.1, x=0).T) - KELVIN_OFFSET


def chaleur_latente_eau_bar_kj_kg(pression_bar: float) -> float:
    """Chaleur latente de vaporisation/condensation de l'eau à P (kJ/kg)."""
    return enthalpie_vapeur_saturee_kj_kg(pression_bar) - enthalpie_liquide_sature_kj_kg(
        pression_bar
    )


# ---------------------------------------------------------------------------
# Équipements unitaires
# ---------------------------------------------------------------------------


def melangeur(
    nom_sortie: str,
    flux_entrees: Sequence[Flux],
    temperature_sortie_c: Optional[float] = None,
    cp_par_flux: Optional[Sequence[float]] = None,
    pression_sortie_bar: Optional[float] = None,
) -> Flux:
    """
    Mélange adiabatique (ou à température imposée) de plusieurs flux.

    Si `temperature_sortie_c` est None, calcule la température de mélange pondérée
    par `m_i * Cp_i` (avec Cp uniforme par défaut si `cp_par_flux` est None).
    """
    if not flux_entrees:
        raise ValueError("Le mélangeur requiert au moins un flux d'entrée.")

    debits_sortie = {comp: 0.0 for comp in COMPOSES}
    for flux in flux_entrees:
        for comp in COMPOSES:
            debits_sortie[comp] += flux.debits_kgh[comp]

    if temperature_sortie_c is not None:
        t_out = float(temperature_sortie_c)
    else:
        cps = cp_par_flux if cp_par_flux is not None else [1.0] * len(flux_entrees)
        denom = sum(f.debit_total_kgh() * cp for f, cp in zip(flux_entrees, cps))
        if denom > 0.0:
            num = sum(
                f.debit_total_kgh() * cp * f.temperature_c
                for f, cp in zip(flux_entrees, cps)
            )
            t_out = num / denom
        else:
            t_out = flux_entrees[0].temperature_c

    if pression_sortie_bar is not None:
        p_out = float(pression_sortie_bar)
    else:
        p_out = min(f.pression_bar for f in flux_entrees)

    return Flux(
        nom=nom_sortie,
        debits_kgh=debits_sortie,
        temperature_c=t_out,
        pression_bar=p_out,
    )


def _avancement_reaction_limitant(
    moles: Dict[str, float],
    stoech: Dict[str, float],
    conversion: float,
) -> Tuple[float, str]:
    """
    Calcule l'avancement molaire (kmol/h) basé sur le réactif limitant
    et retourne (avancement, nom_du_reactif_limitant).
    """
    capacites: List[Tuple[float, str]] = []
    for comp, coeff in stoech.items():
        if coeff < 0.0:
            capacite = moles[comp] / abs(coeff)
            capacites.append((capacite, comp))
    cap_min, limitant = min(capacites, key=lambda pair: pair[0])
    xi = max(0.0, conversion) * max(0.0, cap_min)
    return xi, limitant


def reacteur_attaque(
    flux_entree: Flux,
    conversion_r1: float,
    conversion_r2: float,
    temperature_c: float,
    pression_bar: float,
    enthalpies_formation_kj_mol: Dict[str, float],
    nom_sortie: str = "S4",
) -> Tuple[Flux, Dict[str, object]]:
    """
    Réacteur d'attaque isotherme (R-1) exécutant R2 puis R1 sur le réactif limitant.

    - R2 : CaCO3 + H2SO4 + H2O -> CaSO4·2H2O + CO2
    - R1 : Ca3(PO4)2 + 3 H2SO4 + 6 H2O -> 2 H3PO4 + 3 CaSO4·2H2O

    Calcule les débits de sortie à partir des masses molaires et la puissance
    thermique de réaction à partir des enthalpies de formation ΔHf.
    """
    moles = {
        comp: flux_entree.debits_kgh[comp] / MASSES_MOLAIRES[comp]
        for comp in COMPOSES
    }

    # R2 en premier (neutralisation rapide du CaCO3 par l'acide sulfurique)
    xi_r2, limitant_r2 = _avancement_reaction_limitant(
        moles, STOICHIOMETRIE_R2, conversion_r2
    )
    for comp, coeff in STOICHIOMETRIE_R2.items():
        moles[comp] = max(0.0, moles[comp] + coeff * xi_r2)

    # R1 ensuite sur l'acide sulfurique et l'eau restants
    xi_r1, limitant_r1 = _avancement_reaction_limitant(
        moles, STOICHIOMETRIE_R1, conversion_r1
    )
    for comp, coeff in STOICHIOMETRIE_R1.items():
        moles[comp] = max(0.0, moles[comp] + coeff * xi_r1)

    debits_sortie = {
        comp: moles[comp] * MASSES_MOLAIRES[comp] for comp in COMPOSES
    }
    flux_sortie = Flux(
        nom=nom_sortie,
        debits_kgh=debits_sortie,
        temperature_c=temperature_c,
        pression_bar=pression_bar,
    )

    # Enthalpies molaires de réaction (kJ/mol = MJ/kmol)
    dhr1_kj_mol = sum(
        coeff * enthalpies_formation_kj_mol[comp]
        for comp, coeff in STOICHIOMETRIE_R1.items()
    )
    dhr2_kj_mol = sum(
        coeff * enthalpies_formation_kj_mol[comp]
        for comp, coeff in STOICHIOMETRIE_R2.items()
    )

    # Puissance thermique de réaction : MJ/h -> kW et MW (< 0 : exothermique)
    q_rxn_mjh = xi_r1 * dhr1_kj_mol + xi_r2 * dhr2_kj_mol
    q_rxn_kw = (q_rxn_mjh * KJ_PAR_MJ) / SECONDES_PAR_HEURE
    q_rxn_mw = q_rxn_kw / KW_PAR_MW

    infos: Dict[str, object] = {
        "xi_r1_kmolh": xi_r1,
        "xi_r2_kmolh": xi_r2,
        "limitant_r1": limitant_r1,
        "limitant_r2": limitant_r2,
        "dhr1_kj_mol": dhr1_kj_mol,
        "dhr2_kj_mol": dhr2_kj_mol,
        "q_rxn_kw": q_rxn_kw,
        "q_rxn_mw": q_rxn_mw,
    }
    return flux_sortie, infos


def separateur_composants(
    flux_entree: Flux,
    fractions_vers_tete: Dict[str, float],
    nom_tete: str,
    nom_pied: str,
    temperature_tete_c: Optional[float] = None,
    pression_tete_bar: Optional[float] = None,
    temperature_pied_c: Optional[float] = None,
    pression_pied_bar: Optional[float] = None,
) -> Tuple[Flux, Flux]:
    """
    Séparateur par fractions massiques par composé (utilisé pour FC-1, SEP-1, SEP-2).

    Garantit la conservation exacte de chaque espèce : pied = entrée - tête.
    """
    debits_tete: Dict[str, float] = {}
    debits_pied: Dict[str, float] = {}

    for comp in COMPOSES:
        frac = min(1.0, max(0.0, float(fractions_vers_tete.get(comp, 0.0))))
        m_in = flux_entree.debits_kgh[comp]
        m_tete = frac * m_in
        debits_tete[comp] = m_tete
        debits_pied[comp] = m_in - m_tete

    flux_tete = Flux(
        nom=nom_tete,
        debits_kgh=debits_tete,
        temperature_c=(
            temperature_tete_c
            if temperature_tete_c is not None
            else flux_entree.temperature_c
        ),
        pression_bar=(
            pression_tete_bar
            if pression_tete_bar is not None
            else flux_entree.pression_bar
        ),
    )
    flux_pied = Flux(
        nom=nom_pied,
        debits_kgh=debits_pied,
        temperature_c=(
            temperature_pied_c
            if temperature_pied_c is not None
            else flux_entree.temperature_c
        ),
        pression_bar=(
            pression_pied_bar
            if pression_pied_bar is not None
            else flux_entree.pression_bar
        ),
    )
    return flux_tete, flux_pied


def prechauffeur_hx1(
    flux_acide: Flux,
    activer: bool,
    debit_condensat_kgh: float,
    cp_acide_kj_kgk: float,
    temp_cond_entree_c: float,
    temp_cond_sortie_c: float,
    pression_cond_bar: float,
    nom_sortie: str = "S15",
) -> Tuple[Flux, Dict[str, float]]:
    """
    Préchauffeur HX-1 (activable) récupérant la chaleur sensible des condensats
    de H-1 (118 °C -> 80 °C) via les enthalpies CoolProp.
    """
    if not activer or flux_acide.debit_total_kgh() <= 0.0:
        flux_out = flux_acide.copier(nom_sortie)
        return flux_out, {"q_hx1_kw": 0.0, "q_hx1_mw": 0.0, "debit_condensat_kgh": 0.0}

    h_in = enthalpie_eau_liquide_kj_kg(temp_cond_entree_c, pression_cond_bar)
    h_out = enthalpie_eau_liquide_kj_kg(temp_cond_sortie_c, pression_cond_bar)
    q_hx1_kjh = max(0.0, debit_condensat_kgh * (h_in - h_out))

    delta_t = q_hx1_kjh / (flux_acide.debit_total_kgh() * cp_acide_kj_kgk)
    flux_out = flux_acide.copier(nom_sortie)
    flux_out.temperature_c = flux_acide.temperature_c + delta_t

    q_hx1_kw = q_hx1_kjh / SECONDES_PAR_HEURE
    return flux_out, {
        "q_hx1_kw": q_hx1_kw,
        "q_hx1_mw": q_hx1_kw / KW_PAR_MW,
        "debit_condensat_kgh": debit_condensat_kgh,
        "t_sortie_c": flux_out.temperature_c,
    }


def evaporateur_ev1(
    flux_entree: Flux,
    debit_eau_a_evaporer_kgh: float,
    pression_ev_bar: float,
    cp_liquide_kj_kgk: float,
    temperature_ref_c: float,
    nom_vapeur: str = "S17",
    nom_liquide: str = "S_ev_liq",
) -> Tuple[Flux, Flux, Dict[str, float]]:
    """
    Évaporateur sous vide EV-1 à taux d'évaporation imposé (sans flash rigoureux).

    Bilan enthalpique adiabatique : la chaleur latente d'évaporation de S17 sous
    `pression_ev_bar` (calculée via CoolProp) est prélevée sur le courant liquide
    circulant, fixant la température liquide de sortie autour de ~83 °C.
    """
    m_evap = min(max(0.0, debit_eau_a_evaporer_kgh), flux_entree.debits_kgh["H2O"])
    debits_vap = {c: 0.0 for c in COMPOSES}
    debits_vap["H2O"] = m_evap

    debits_liq = dict(flux_entree.debits_kgh)
    debits_liq["H2O"] -= m_evap

    m_tot_in = flux_entree.debit_total_kgh()
    t_ev = temperature_ref_c
    dh_vap_kj_kg = 0.0

    # Résolution itérative rapide (4 itérations) pour cohérence de h_v(P_ev, T_ev)
    if m_tot_in > 0.0:
        for _ in range(5):
            h_vap = enthalpie_vapeur_eau_kj_kg(t_ev, pression_ev_bar)
            h_liq_eau = enthalpie_eau_liquide_kj_kg(t_ev, P_ATM_BAR)
            dh_vap_kj_kg = h_vap - h_liq_eau
            t_ev = flux_entree.temperature_c - (m_evap * dh_vap_kj_kg) / (
                m_tot_in * cp_liquide_kj_kgk
            )

    flux_vapeur = Flux(
        nom=nom_vapeur,
        debits_kgh=debits_vap,
        temperature_c=t_ev,
        pression_bar=pression_ev_bar,
    )
    flux_liquide = Flux(
        nom=nom_liquide,
        debits_kgh=debits_liq,
        temperature_c=t_ev,
        pression_bar=pression_ev_bar,
    )

    q_evap_kw = (m_evap * dh_vap_kj_kg) / SECONDES_PAR_HEURE
    infos = {
        "temperature_ev_c": t_ev,
        "dh_vap_kj_kg": dh_vap_kj_kg,
        "q_evap_kw": q_evap_kw,
        "q_evap_mw": q_evap_kw / KW_PAR_MW,
        "debit_evapore_kgh": m_evap,
    }
    return flux_vapeur, flux_liquide, infos


def diviseur_circulation(
    flux_entree: Flux,
    debit_circulation_kgh: float,
    nom_circulation: str = "S18",
    nom_produit: str = "S19",
) -> Tuple[Flux, Flux]:
    """
    Diviseur (Splitter) envoyant un débit fixe `debit_circulation_kgh` vers S18
    et le reste vers le produit S19, à composition, T et P identiques.
    """
    m_tot = flux_entree.debit_total_kgh()
    if m_tot <= 0.0:
        return flux_entree.copier(nom_circulation), flux_entree.copier(nom_produit)

    m_circ = min(max(0.0, debit_circulation_kgh), m_tot)
    frac_circ = m_circ / m_tot
    debits_circ = {c: flux_entree.debits_kgh[c] * frac_circ for c in COMPOSES}
    debits_prod = {c: flux_entree.debits_kgh[c] - debits_circ[c] for c in COMPOSES}

    flux_circ = Flux(
        nom=nom_circulation,
        debits_kgh=debits_circ,
        temperature_c=flux_entree.temperature_c,
        pression_bar=flux_entree.pression_bar,
    )
    flux_prod = Flux(
        nom=nom_produit,
        debits_kgh=debits_prod,
        temperature_c=flux_entree.temperature_c,
        pression_bar=flux_entree.pression_bar,
    )
    return flux_circ, flux_prod


def pompe_circulation(
    flux_entree: Flux,
    delta_p_bar: float,
    rendement: float,
    masse_volumique_kgm3: float,
    cp_kj_kgk: float,
    nom_sortie: str = "S20",
) -> Tuple[Flux, Dict[str, float]]:
    """
    Pompe centrifuge P-1 : élève la pression de ΔP et calcule la puissance
    hydraulique/électrique et l'échauffement associé du fluide.
    """
    m_kgh = flux_entree.debit_total_kgh()
    debit_vol_m3h = m_kgh / masse_volumique_kgm3 if masse_volumique_kgm3 > 0.0 else 0.0
    # J/h = m3/h * Pa ; kJ/h = J/h / 1000
    delta_p_pa = delta_p_bar * PA_PAR_BAR
    w_p1_kjh = (debit_vol_m3h * delta_p_pa) / (max(rendement, 1.0e-6) * KJ_PAR_MJ)
    delta_t = w_p1_kjh / (m_kgh * cp_kj_kgk) if m_kgh > 0.0 else 0.0

    flux_sortie = flux_entree.copier(nom_sortie)
    flux_sortie.pression_bar = flux_entree.pression_bar + delta_p_bar
    flux_sortie.temperature_c = flux_entree.temperature_c + delta_t

    w_p1_kw = w_p1_kjh / SECONDES_PAR_HEURE
    return flux_sortie, {
        "w_p1_kw": w_p1_kw,
        "w_p1_mw": w_p1_kw / KW_PAR_MW,
        "delta_t_c": delta_t,
    }


def rechauffeur_h1(
    flux_entree: Flux,
    temperature_sortie_c: float,
    cp_kj_kgk: float,
    pression_vapeur_bar: float,
    temperature_condensat_c: float,
    nom_sortie: str = "S21",
) -> Tuple[Flux, Dict[str, float]]:
    """
    Échangeur réchauffeur H-1 chauffant la boucle à `temperature_sortie_c`
    avec de la vapeur saturée à `pression_vapeur_bar` (condensat sortant à
    `temperature_condensat_c`). Les enthalpies vapeur/condensat viennent de CoolProp.
    """
    m_kgh = flux_entree.debit_total_kgh()
    q_h1_kjh = max(0.0, m_kgh * cp_kj_kgk * (temperature_sortie_c - flux_entree.temperature_c))

    h_vap = enthalpie_vapeur_saturee_kj_kg(pression_vapeur_bar)
    h_cond = enthalpie_eau_liquide_kj_kg(temperature_condensat_c, pression_vapeur_bar)
    dh_vapeur_kj_kg = h_vap - h_cond

    # Également la chaleur latente pure à saturation pour comparaison documentée
    dh_sat_pure_kj_kg = chaleur_latente_eau_bar_kj_kg(pression_vapeur_bar)

    m_vapeur_kgh = q_h1_kjh / dh_vapeur_kj_kg if dh_vapeur_kj_kg > 0.0 else 0.0

    flux_sortie = flux_entree.copier(nom_sortie)
    flux_sortie.temperature_c = temperature_sortie_c

    q_h1_kw = q_h1_kjh / SECONDES_PAR_HEURE
    return flux_sortie, {
        "q_h1_kw": q_h1_kw,
        "q_h1_mw": q_h1_kw / KW_PAR_MW,
        "debit_vapeur_kgh": m_vapeur_kgh,
        "debit_vapeur_th": m_vapeur_kgh / KG_PAR_TONNE,
        "h_vap_entree_kj_kg": h_vap,
        "h_cond_sortie_kj_kg": h_cond,
        "dh_vapeur_kj_kg": dh_vapeur_kj_kg,
        "dh_sat_pure_kj_kg": dh_sat_pure_kj_kg,
        "t_sat_vapeur_c": temperature_saturation_eau_c(pression_vapeur_bar),
    }


def condenseur_c1(
    flux_vapeur: Flux,
    temperature_sortie_c: float,
    delta_t_eau_mer_k: float,
    cp_eau_mer_kj_kgk: float,
    nom_condensat: str = "S_cond_C1",
) -> Tuple[Flux, Dict[str, float]]:
    """
    Condenseur sous vide C-1 condensant S17 à sa pression et le refroidissant
    jusqu'à `temperature_sortie_c` à l'aide d'eau de mer (ΔT imposé).
    """
    m_vap_kgh = flux_vapeur.debit_total_kgh()
    h_in = enthalpie_vapeur_eau_kj_kg(flux_vapeur.temperature_c, flux_vapeur.pression_bar)
    h_out = enthalpie_eau_liquide_kj_kg(temperature_sortie_c, flux_vapeur.pression_bar)
    dh_cond_kj_kg = max(0.0, h_in - h_out)

    q_c1_kjh = m_vap_kgh * dh_cond_kj_kg
    q_c1_kw = q_c1_kjh / SECONDES_PAR_HEURE
    m_eau_mer_kgh = q_c1_kjh / (cp_eau_mer_kj_kgk * delta_t_eau_mer_k)

    # Chaleur latente de condensation pure à P_ev pour information
    dh_lat_p_kj_kg = chaleur_latente_eau_bar_kj_kg(flux_vapeur.pression_bar)

    flux_condensat = flux_vapeur.copier(nom_condensat)
    flux_condensat.temperature_c = temperature_sortie_c

    return flux_condensat, {
        "q_c1_kw": q_c1_kw,
        "q_c1_mw": q_c1_kw / KW_PAR_MW,
        "debit_condensat_kgh": m_vap_kgh,
        "debit_condensat_th": m_vap_kgh / KG_PAR_TONNE,
        "debit_eau_mer_kgh": m_eau_mer_kgh,
        "debit_eau_mer_th": m_eau_mer_kgh / KG_PAR_TONNE,
        "h_vap_entree_kj_kg": h_in,
        "h_liq_sortie_kj_kg": h_out,
        "dh_lat_saturation_kj_kg": dh_lat_p_kj_kg,
    }


def resoudre_wegstein(
    fonction_boucle: Callable[[np.ndarray], Tuple[np.ndarray, object]],
    x_init: np.ndarray,
    tolerance_relative: float,
    max_iterations: int,
    q_min: float,
    q_max: float,
    seuil_denom: float,
    plancher_relatif: float,
) -> Tuple[np.ndarray, object, List[Dict[str, float]], bool]:
    """
    Résout x = g(x) par substitution successive avec accélération de Wegstein bornée.

    Retourne :
    - x_final : vecteur convergé
    - resultat_final : objet métier renvoyé par `fonction_boucle` à la convergence
    - historique : liste de dictionnaires par itération (erreur relative, norme, q moyen)
    - a_converge : booléen indiquant si la tolérance a été atteinte
    """
    x = np.array(x_init, dtype=float)
    x_prev: Optional[np.ndarray] = None
    g_prev: Optional[np.ndarray] = None
    historique: List[Dict[str, float]] = []
    a_converge = False
    resultat_final: object = None

    for it in range(1, max_iterations + 1):
        g, resultat = fonction_boucle(x)
        resultat_final = resultat

        denom_rel = np.maximum(np.abs(g), plancher_relatif)
        err_rel = float(np.max(np.abs(g - x) / denom_rel))
        norme_residu = float(np.linalg.norm(g - x))

        if x_prev is None or g_prev is None:
            # Première itération : substitution directe
            x_next = g.copy()
            q_moyen = 0.0
        else:
            dx = x - x_prev
            dg = g - g_prev
            x_next = np.empty_like(x)
            q_vals: List[float] = []
            for i in range(len(x)):
                if abs(dx[i]) > seuil_denom:
                    s = dg[i] / dx[i]
                    if abs(s - 1.0) > seuil_denom and s < 0.9999:
                        q_i = float(np.clip(s / (s - 1.0), q_min, q_max))
                    else:
                        q_i = 0.0
                    x_next[i] = q_i * x[i] + (1.0 - q_i) * g[i]
                    q_vals.append(q_i)
                else:
                    x_next[i] = g[i]
            q_moyen = float(np.mean(q_vals)) if q_vals else 0.0

        historique.append(
            {
                "iteration": float(it),
                "erreur_rel": err_rel,
                "norme_residu_kgh": norme_residu,
                "q_wegstein_moyen": q_moyen,
            }
        )

        if err_rel < tolerance_relative:
            a_converge = True
            x = g.copy()
            break

        x_prev = x.copy()
        g_prev = g.copy()
        x = np.maximum(x_next, 0.0)

    return x, resultat_final, historique, a_converge
