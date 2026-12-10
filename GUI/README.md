# Interface graphique (Streamlit)

## Outil retenu et justification

L'interface graphique est développée avec **Streamlit** (`GUI/app.py`, architecture multipage dans `GUI/pages/`) :

- Exécution directe des modèles scientifiques Python (`Python/data.py`, `blocks.py`, `flowsheet_A.py`, `flowsheet_B.py`, `validation.py`) sans couche API intermédiaire.
- Navigation multipage via `st.navigation` avec partage des paramètres et résultats via `st.session_state`.
- Thème sombre bleu nuit (`GUI/.streamlit/config.toml` et `GUI/style.py`).
- Mise à jour interactive en temps réel des bilans matière et énergie, des graphiques `matplotlib` et de l'export Excel `.xlsx`.

## Dépendances

- **Python** : 3.11+ (testé avec Python 3.13.0)
- **Bibliothèques** : listées dans `../Python/requirements.txt` (`streamlit`, `matplotlib`, `numpy`, `pandas`, `pillow`, `openpyxl`, `CoolProp`).

Installation depuis la racine du dépôt :

```powershell
python -m pip install -r Python/requirements.txt
```

## Commande de lancement

Depuis la racine du dépôt :

```powershell
streamlit run GUI/app.py
```

Sous Windows (si plusieurs versions de Python sont installées) :

```powershell
py -3.13 -m streamlit run GUI/app.py
```

*(Le fichier `GUI/app.py` ajoute automatiquement le dossier `Python/` au `sys.path`.)*

## Pages de l'application

Le menu latéral suit l'ordre ci-dessous :

1. **Accueil** (`GUI/pages/accueil.py`) : présentation du projet, photo de l'usine (`GUI/assets/usine_h3po4.jpg`), bouton **Abstract** ouvrant la description détaillée du procédé (`GUI/pages/abstract.py`) et accès direct aux Flowsheets A et B ainsi qu'aux modules d'analyse.
2. **Tableau de bord** (`GUI/pages/tableau_de_bord.py`) : bouton « Lancer la simulation », trois résultats clés calculés (gypse produit, CO₂ dégagé, Ca₃(PO₄)₂ résiduel) et six cartes de navigation.
3. **Paramètres** (`GUI/pages/parametres.py`) : saisie et partage des conversions, débits d'alimentation, fractions de séparation (`FC-1`, `SEP-1`, `SEP-2`) et activation du préchauffeur `HX-1`.
4. **Flowsheet A** (`GUI/pages/flowsheet_a.py`) : bilans matière et énergie de la Section A (flux `S1` à `S13`) et schéma du procédé.
5. **Flowsheet B** (`GUI/pages/flowsheet_b.py`) : bilans matière et énergie de la Section B (flux `S14` à `S21` et condensat `C-1`) et schéma du procédé.
6. **Validation** (`GUI/pages/validation.py`) : comparaison aux repères PMP (`OK` si écart relatif $< 1\,\%$, sinon `À EXPLIQUER`).
7. **Convergence** (`GUI/pages/convergence.py`) : suivi de l'erreur relative Wegstein (critère $< 10^{-6}$) pour `REC-1` et la boucle `S21`.
8. **Sensibilité** (`GUI/pages/sensibilite.py`) : grille 3×3 montrant l'effet de la conversion `R1`, du débit $\text{H}_2\text{SO}_4$ (`S2`) et de l'eau de lavage (`S7`).
9. **Export et à propos** (`GUI/pages/export_a_propos.py`) : téléchargement du classeur Excel (`.xlsx`), aperçu des flux et présentation du projet.

## Entrées, unités et plages de validité

Tous les paramètres sont configurables depuis la page **Paramètres** :

### Section A — Réactions & Alimentation

| Paramètre | Unité | Plage de validité | Valeur nominale |
| --- | --- | --- | --- |
| Conversion `R1` ($\text{Ca}_3(\text{PO}_4)_2$) | `%` | `75.0` – `100.0` (pas `0.5`) | `95.0` |
| Conversion `R2` ($\text{CaCO}_3$) | `%` | `80.0` – `100.0` (pas `0.5`) | `100.0` |
| Débit $\text{H}_2\text{SO}_4$ dans `S2` | `t/h` | `80.0` – `240.0` (pas `1.0`) | `164.0` |
| Eau de lavage `S7` | `t/h` | `100.0` – `320.0` (pas `1.0`) | `200.4` |

### Section A — Fractions de séparation (`FC-1`, `SEP-1`, `SEP-2`)

| Paramètre | Unité | Plage de validité | Valeur nominale |
| --- | --- | --- | --- |
| `FC-1` : fraction $\text{H}_2\text{O}$ vers `S6` | `%` | `5.0` – `25.0` (pas `0.1`) | `11.18` |
| `SEP-1` : $\text{H}_3\text{PO}_4$ vers gâteau `S9` | `%` | `0.5` – `10.0` (pas `0.05`) | `3.05` |
| `SEP-1` : $\text{H}_2\text{SO}_4$ vers gâteau `S9` | `%` | `0.5` – `10.0` (pas `0.05`) | `2.78` |
| `SEP-1` : $\text{H}_2\text{O}$ vers gâteau `S9` | `%` | `5.0` – `30.0` (pas `0.1`) | `16.80` |
| `SEP-2` : $\text{H}_3\text{PO}_4$ vers produit `S11` | `%` | `15.0` – `50.0` (pas `0.1`) | `31.42` |
| `SEP-2` : $\text{H}_2\text{SO}_4$ vers produit `S11` | `%` | `15.0` – `50.0` (pas `0.1`) | `28.60` |
| `SEP-2` : $\text{H}_2\text{O}$ vers produit `S11` | `%` | `10.0` – `45.0` (pas `0.1`) | `24.41` |

> **Limite du modèle** : les séparateurs utilisent des fractions empiriques fixées et ne prédisent pas l'équilibre solide-liquide réel ni la filtrabilité lors de variations extrêmes.

### Section B — Concentration

| Paramètre | Type | Valeur nominale |
| --- | --- | --- |
| Activer le préchauffeur `HX-1` | Booléen (interrupteur) | `Désactivé` (`False`) |

## Interprétation des sorties (pages et résultats)

1. **Tableau de bord** :
   - Résultats clés calculés dynamiquement : gypse produit ($\text{CaSO}_4\cdot 2\text{H}_2\text{O}$, `t/h`), $\text{CO}_2$ dégagé (`S6`, `t/h`) et $\text{Ca}_3(\text{PO}_4)_2$ résiduel (`S9`, `t/h`).
2. **Flowsheet A et Flowsheet B** : débits massiques par espèce (`t/h`), température (`°C`), pression (`bar`), bilans énergétiques et schéma annoté des blocs et courants principaux.
3. **Validation** : comparaison aux repères PMP (`OK` si écart relatif $< 1\,\%$, sinon `À EXPLIQUER` avec justification).
4. **Convergence** : évolution de l'erreur relative de la méthode de Wegstein (critère $< 10^{-6}$) pour `REC-1` et la boucle de circulation `S21`.
5. **Sensibilité** : grille 3×3 montrant l'effet de la conversion `R1`, du débit $\text{H}_2\text{SO}_4$ (`S2`) et de l'eau de lavage (`S7`) sur les titres $\text{P}_2\text{O}_5$, le gypse et la vapeur `H-1`.
6. **Export et à propos** : bouton `Exporter le bilan Excel (.xlsx)` générant les onglets `Flux_S1_S21`, `Validation` et `Parametres`.

## Scénario de démonstration reproductible

1. Lancer l'application avec la commande ci-dessus et conserver toutes les valeurs nominales par défaut (`R1 = 95.0 %`, `R2 = 100.0 %`, `S2 = 164.0 t/h`, `S7 = 200.4 t/h`, `HX-1` désactivé).
2. Vérifier dans **Validation** que les bilans matière sont marqués `OK` (écart $< 1\,\%$) et observer la convergence de Wegstein ($< 10^{-6}$) dans **Convergence**.
3. Ouvrir **Paramètres**, activer l'interrupteur **Activer le préchauffeur HX-1**, puis constater dans **Flowsheet B** la hausse de température de `S15` ainsi que la réduction de la charge thermique `Q_H1` et du débit de vapeur `H-1`.
4. Ouvrir **Export et à propos** et cliquer sur **Exporter le bilan Excel (.xlsx)** pour archiver les résultats.
