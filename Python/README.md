# Simulateur de bilan matière et énergie — Acide phosphorique (procédé dihydrate, base PMP)

Application Python et interface Streamlit reproduisant le bilan matière et énergie d'une unité d'acide phosphorique par voie humide (procédé dihydrate) pour valider une simulation **DWSIM** :

- **Section A** : attaque de la roche phosphatée (`MIX-1`, réacteur isotherme `R-1`), refroidissement flash (`FC-1`), lavage (`MIX-2`), filtration (`SEP-1`), répartition produit/recyclage (`SEP-2`) et boucle de recyclage `REC-1`.
- **Section B** : concentration sous vide sur **1 échelon sur 4** (`HX-1` activable, `MIX-3`, évaporateur `EV-1`, diviseur `Splitter`, pompe `P-1`, réchauffeur vapeur `H-1`, condenseur sous vide `C-1`) avec boucle de circulation fermée.

---

## Important : portée des valeurs de référence

> **Avertissement méthodologique :**
> 1. Les « valeurs attendues » intégrées dans [`validation.py`](validation.py) et [`data.py`](data.py) proviennent d'un **bilan calculé à la main** basé sur des hypothèses simplifiées d'avant-projet ; elles ne proviennent **ni d'une simulation DWSIM**, **ni de mesures industrielles d'usine**.
> 2. Les séparateurs (`FC-1`, `SEP-1`, `SEP-2`) utilisent des **fractions de séparation empiriques fixées** : ils **reproduisent** le bilan de référence mais **ne prédisent pas** l'équilibre thermodynamique réel ou la filtrabilité lors de variations extrêmes des conditions opératoires.
> 3. Aucun résultat n'est forcé pour coïncider artificiellement avec les valeurs attendues : les écarts (notamment sur la vapeur de chauffe de `H-1` calculée par CoolProp) sont affichés et expliqués.

---

## Structure du projet

| Fichier | Rôle |
| --- | --- |
| `data.py` | Composés, masses molaires, enthalpies de formation $\Delta H_f^\circ$, flux d'entrée, paramètres opératoires et repères de validation (zéro nombre magique ailleurs) |
| `blocks.py` | Structure `Flux`, utilitaires thermodynamiques `CoolProp`, modèles d'équipements (`MIX`, `R-1`, `SEP`, `HX-1`, `EV-1`, `Splitter`, `P-1`, `H-1`, `C-1`) et solveur de Wegstein |
| `flowsheet_A.py` | Simulation et convergence `REC-1` de la Section A, calcul du P2O5 produit et perdu dans le gâteau |
| `flowsheet_B.py` | Simulation et convergence de la boucle de circulation d'un échelon de la Section B |
| `validation.py` | Tableaux comparatifs (`pandas`) des flux (`S1` à `S21`) et des indicateurs de validation (`OK` si écart < 1 %, sinon `À EXPLIQUER`) |
| `app.py` | Interface interactive Streamlit (paramètres latéraux, flux, schéma flowsheet, validation, convergence Wegstein, analyse de sensibilité, export Excel) |
| `tests/` | Suite de tests `pytest` (bilans matière par bloc, convergence des boucles, concordance à 1 % sur les bilans matière attendus) |

---

## Hypothèses de modélisation

- **Unités internes** : `kg/h`, `°C`, `bar` (absolus), `kJ/kg`, `kJ/(kg·K)`, `kW`. Affichage en `t/h` et `MW`.
- **Réactions dans `R-1` (78 °C)** :
  - `R2` : $\text{CaCO}_3 + \text{H}_2\text{SO}_4 + \text{H}_2\text{O} \rightarrow \text{CaSO}_4\cdot 2\text{H}_2\text{O} + \text{CO}_2$ (100 % sur le réactif limitant)
  - `R1` : $\text{Ca}_3(\text{PO}_4)_2 + 3\text{H}_2\text{SO}_4 + 6\text{H}_2\text{O} \rightarrow 2\text{H}_3\text{PO}_4 + 3\text{CaSO}_4\cdot 2\text{H}_2\text{O}$ (95 % sur le réactif limitant)
  - Stoechiométrie calculée dynamiquement à partir des masses molaires de `data.py`.
  - Puissance thermique de réaction calculée à partir des $\Delta H_f^\circ$ (modifiables dans `data.py`).
- **Teneur en $\text{P}_2\text{O}_5$** : $\text{P}_2\text{O}_5 = \text{H}_3\text{PO}_4 \times \frac{142}{2 \times 98}$.
- **Section B (concentration)** :
  - Taux d'évaporation imposé dans `EV-1` ($77{,}3\%$ de l'eau de `S14`) sous $0{,}101\text{ bar}$ sans flash rigoureux ; bilan enthalpique adiabatique utilisant les enthalpies `CoolProp` de l'eau et de la vapeur d'eau.
  - Vapeur de chauffe `H-1` : vapeur saturée sèche ($Q = 1$) à $3\text{ bar}$ ($T_\text{sat} \approx 133{,}5\,^\circ\text{C}$), condensats sortant sous-refroidis à $118\,^\circ\text{C}$ (cohérent avec l'entrée de `HX-1`).
  - `HX-1` (si activé) : couplé au débit réel de condensats issus de `H-1` refroidis de $118\,^\circ\text{C}$ à $80\,^\circ\text{C}$.
  - Condenseur `C-1` : condensation totale de `S17` sous $0{,}101\text{ bar}$ avec sortie liquide à $40\,^\circ\text{C}$, refroidi par eau de mer ($\Delta T = 10\text{ K}$, $C_p = 4{,}0\text{ kJ/(kg}\cdot\text{K)}$).
- **Convergence** : substitution successive accélérée par la méthode de **Wegstein** bornée, critère d'arrêt relatif $< 10^{-6}$.

---

## Installation et utilisation

### Prérequis
Python 3.11+ avec `numpy`, `scipy`, `pandas`, `matplotlib`, `streamlit`, `openpyxl`, `pytest`, `CoolProp`.

### Lancer les tests
```bash
pytest
```
*(Ou sous Windows si Python 3.13 est invoqué via le lanceur `py` : `py -3.13 -m pytest`)*

### Lancer l'interface Streamlit
```bash
streamlit run app.py
```
*(Ou `py -3.13 -m streamlit run app.py`)*
