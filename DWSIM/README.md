# Simulation DWSIM — Unité d'acide phosphorique (Sections A et B)

## 1. Fichier natif et environnement

- **Fichier natif DWSIM** : [`PROJET_DACIDE_PHOSPHORIQUe5_backup.dwxmz`](PROJET_DACIDE_PHOSPHORIQUe5_backup.dwxmz)
  *(archive compressée `.dwxmz` intégrant le flowsheet XML et la base SQLite des composés utilisateurs `User`)*.
- **Version DWSIM utilisée** : **DWSIM 9.0.5.0** (interface Classic UI, Microsoft Windows 10).
- **Système d'unités** : `SI_ENG` (`DWSIM.SharedClasses.SystemsOfUnits.SI_ENG` — températures en °C/K, pressions en bar, débits massiques en t/h et kg/s, puissances thermiques en kW).
[text]

## 2. Composés chimiques et base de données

Huit composés sont déclarés dans la simulation :

| Composé DWSIM | Formule | N° CAS | Masse molaire (g/mol) | Base source | Remarque |
| --- | --- | --- | --- | --- | --- |
| `Water` | `H2O` | `7732-18-5` | `18.0153` | `ChemSep` | Composé standard |
| `Carbon dioxide` | `CO2` | `124-38-9` | `44.0095` | `ChemSep` | Composé standard |
| `Phosphoric acid` | `H3PO4` | `7664-38-2` | `97.9952` | `User` (embarqué) | Composé personnalisé |
| `Sulfuric acid` | `H2SO4` | `7664-93-9` | `98.0800` | `User` (embarqué) | Composé personnalisé |
| `Gypsum` | `CaSO4.2H2O` | `10101-41-4` | `172.1720` | `User` (embarqué) | Solide déclaré `IsSolid=false` |
| `Calcium carbonate` | `CaCO3` | `471-34-1` | `100.0870` | `User` (embarqué) | Solide déclaré `IsSolid=false` |
| `Silicon dioxide` | `SiO2` | `7631-86-9` | `60.0843` | `User` (embarqué) | Solide inerte (`IsSolid=false`) |
| `Tricalcium phosphate` | `Ca3(PO4)2` | `7758-87-4` | `310.1800` | `User` (embarqué) | Solide déclaré `IsSolid=false` |

---

## 3. Paquet thermodynamique, paramètres d'interaction et solubilité

- **Paquet thermodynamique retenu** : **NRTL** (`NRTLPropertyPackage`, avec `UseHenryConstants = true`).
- **Paramètres d'interaction binaire** : **0 paire** d'interaction binaire renseignée dans le paquet NRTL ; les interactions liquide-liquide non paramétrées et les composés utilisateurs (`User`) sont traités avec les paramètres par défaut du modèle.
- **Données de solubilité** : aucune table de solubilité solide-liquide ni constante de produit de solubilité ($K_{sp}$) n'est renseignée dans DWSIM.
- **Justification et limites pour électrolytes / hydrates / mélanges multisalins** :
  - Un système concentré $\text{H}_3\text{PO}_4\text{–H}_2\text{SO}_4\text{–CaSO}_4\cdot 2\text{H}_2\text{O–H}_2\text{O}$ est fortement **électrolytique** (dissociation ionique, force ionique élevée, chaleur de concentration, élévation du point d'ébullition) et multiphasique (hydrate dihydraté $\text{CaSO}_4\cdot 2\text{H}_2\text{O}$).
  - Le paquet **NRTL standard** (non électrolytique) ne modélise ni la dissociation ionique ni les équilibres de précipitation/solubilité des sels hydratés (à la différence d'un modèle eNRTL ou Pitzer avec données expérimentales).
  - Pour contourner l'absence de modèle solide-liquide prédictif dans ce flowsheet, les solides sont conservés dans les flux avec `IsSolid = false` et leur séparation est imposée explicitement par des `ComponentSeparator` calibrés. **Un flash liquide-vapeur ou un `ComponentSeparator` ne doit donc pas être assimilé à une cristallisation solide-liquide prédictive.**

---

## 4. Hypothèses, spécifications des équipements et scénario nominal

### Scénario nominal (alimentations Section A)

- **`S1` (pulpe de roche phosphatée)** : `333,0 t/h` (`92,5 kg/s`), `25,0 °C`, `1,013 bar`.
- **`S2` (acide sulfurique concentré)** : `166,5 t/h` (`164,0 t/h H2SO4` + `2,5 t/h H2O`), `60,0 °C`, `1,013 bar`.
- **`S7` (eau de lavage)** : `200,4 t/h` (`H2O`), `60,0 °C`, `1,013 bar`.

### Spécifications des équipements

- **Section A — Attaque, flash, lavage et filtration** :
  - `MIX-1`, `MIX-2`, `MIX-3` : mélangeurs adiabatiques.
  - `RCONV-1` : réacteur de conversion (`Phase = Liquid_Solid`, `OutletTemperature = 348,15 K` / `75 °C`) exécutant `R2` (`CaCO3 + H2SO4 + H2O → CaSO4·2H2O + CO2`, conversion **100 %**) et `R1` (`Ca3(PO4)2 + 3 H2SO4 + 6 H2O → 2 H3PO4 + 3 CaSO4·2H2O`, conversion **95 %**).
  - `CS-1` + `CL-1` (`OutletTemperature = 348,15 K` / `75 °C`) : séparation gaz/vapeur (`S6`) et bouillie (`S5`).
  - `CS-2` : séparation solide/liquide (gâteau `S9` / filtrat `S10`).
  - `CS-3` : partage du filtrat entre acide 28 % P₂O₅ (`S11 = 201,111 t/h`) et recyclage (`S12`).
- **Section B — Évaporation / concentration sous vide** :
  - `CL-4` (`OutletTemperature = 323,15 K` / `50 °C`) et `HX-1` (`CalcTempColdOut`) : conditionnement et préchauffage de l'alimentation acide.
  - `MIX-4` : mélange acide préchauffé (`S15`) + boucle de circulation (`S21`).
  - `CS-4` : séparateur représentant l'évaporateur sous vide (vapeur `S17` = `93,800 t/h` sur 4 échelons).
  - `CL-3` (`OutletTemperature = 356,15 K` / `83 °C`) et `SPL-1` : conditionnement et soutirage de l'acide concentré 52,5 % P₂O₅ (`S19` = `107,400 t/h` sur 4 échelons).
  - `HT-1` (`OutletTemperature = 358,25 K` / `85,1 °C`) : réchauffage de la boucle vers `S21b`.
  - `CL-2` (`OutletTemperature = 313,15 K` / `40 °C`) : condenseur des buées `S17` → `CONDENSAT40°`.

---

## 5. Opérations simulées directement vs modèle externe / calibré

- **Opérations simulées directement par DWSIM** : bilans massiques et enthalpiques des mélangeurs (`MIX-1..4`), échangeurs (`CL-1..4`, `HT-1`, `HX-1`), réacteur stœchiométrique (`RCONV-1`) et résolution itérative des boucles (`R-1`, `R-2`).
- **Opérations à spécifications externes / empiriques** : les séparateurs de composés (`CS-1`, `CS-2`, `CS-3`, `CS-4`) reposent sur des fractions de partage imposées à partir du bilan de référence PMP et non sur un calcul rigoureux d'équilibre solide-liquide ou de cristallisation.

---

## 6. Méthode de convergence et reproduction

- **Solveur flowsheet** : `SimultaneousAdjustSolverEnabled = true`, `ForceObjectSolving = true`, `SkipEquilibriumCalculationOnDefinedStreams = true`, tolérances globales de vérification bilan matière = `0,01` (1 %) et bilan énergie = `0,01` (1 %).
- **Blocs de recyclage (`R-1` Section A et `R-2` Section B)** :
  - `AccelerationMethod = None` (substitution successive directe), `MaximumIterations = 50`.
  - Tolérances de convergence : Température `0,1`, Pression `0,1`, Débit massique `0,01`, Fraction vapeur `0,01`, Enthalpie `1`, Entropie `0,01`, Composition `0,001`.
- **Étapes d'ouverture et de reproduction** :
  1. Ouvrir **DWSIM 9.0.5.0** (Classic UI).
  2. Charger `DWSIM/PROJET_DACIDE_PHOSPHORIQUe5_backup.dwxmz` via *File → Open Simulation*.
  3. Vérifier les débits nominaux des courants d'entrée `S1` (`333,0 t/h`), `S2` (`166,5 t/h`) et `S7` (`200,4 t/h`), puis lancer le calcul (*Solve Flowsheet*).
