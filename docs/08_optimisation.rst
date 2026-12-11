Analyse critique et optimisation
================================

Variables de décision, contraintes et critères
----------------------------------------------

L'étude d'optimisation porte sur les paramètres opératoires accessibles dans
l'interface **PMP SimPro** et dans ``Python/data.py`` :

- **Variables de décision étudiées** :

  1. Taux de conversion du phosphate tricalcique ``R1`` dans ``R-1`` (:math:`X_1 \in [75, 100]\,\%`).
  2. Débit d'acide sulfurique concentré ``H2SO4`` dans ``S2`` (:math:`\dot{m}_{\text{H}_2\text{SO}_4, S2} \in [80, 240]\text{ t/h}`).
  3. Débit d'eau de lavage du gâteau ``S7`` (:math:`\dot{m}_{S7} \in [100, 320]\text{ t/h}`).
  4. Activation de la récupération thermique sur condensats via le préchauffeur ``HX-1`` (``False`` vs ``True``).

- **Contraintes industrielles** :

  - Maintenir le titre en :math:`\text{P}_2\text{O}_5` de ``S11`` autour de **28 %**
    et celui de ``S19`` autour de **52,5 %** (spécification commerciale).
  - Éviter un déficit en :math:`\text{H}_2\text{SO}_4` (chute de la formation
    de gypse et du rendement) ainsi qu'un excès excessif (acidité libre élevée
    et baisse de pureté).
  - Conserver un taux de solides maîtrisé dans la bouillie ``S5`` (~33 %) pour
    préserver la filtrabilité du phosphogypse.

- **Critères d'évaluation** : teneur en :math:`\text{P}_2\text{O}_5` (``S11`` et
  ``S19``), production de gypse (``S4``), pertes en :math:`\text{P}_2\text{O}_5`
  au gâteau (``S9``), rendement chimique et consommation de vapeur 3 bar dans
  ``H-1``.

Comparaison du scénario nominal et du scénario amélioré (HX-1)
--------------------------------------------------------------

L'amélioration principale évaluée dans cette étude consiste à activer
l'échangeur de préchauffage ``HX-1`` pour récupérer l'enthalpie sensible des
condensats issus du réchauffeur ``H-1`` (refroidis de ``118,0 °C`` à
``80,0 °C`` sous ``3,0 bar``) afin de préchauffer l'acide dilué ``S14`` avant
son introduction dans la boucle d'évaporation :

.. list-table:: Comparaison entre scénario nominal et scénario avec récupération thermique ``HX-1``
   :header-rows: 1
   :widths: 38 12 25 25

   * - Indicateur (Section B)
     - Unité
     - Scénario nominal (``HX-1`` inactif)
     - Scénario amélioré (``HX-1`` actif)
   * - Température entrée boucle ``S15``
     - °C
     - ``50,00``
     - ``76,72``
   * - Puissance récupérée ``HX-1`` (4 échelons)
     - MW
     - ``0,000``
     - ``4,403`` (``1,101 MW`` / éch.)
   * - Charge thermique ``H-1`` (4 échelons)
     - MW
     - ``65,672``
     - ``61,284`` (``-6,68 %``)
   * - Vapeur 3 bar ``H-1`` / échelon
     - t/h
     - ``26,511``
     - ``24,739`` (**-1,772 t/h/éch.**)
   * - Vapeur 3 bar totale (4 échelons)
     - t/h
     - ``106,043``
     - ``98,956`` (**-7,087 t/h**)
   * - Production acide 52,5 % (4 échelons)
     - t/h
     - ``107,256``
     - ``107,256`` (inchangée)

Compromis énergie / rendement / pureté
--------------------------------------

1. **Intégration énergétique par ``HX-1`` (gain net sans compromis)** :
   l'activation de ``HX-1`` réduit la consommation de vapeur vive de **6,68 %**
   (**7,09 t/h** économisés sur les 4 échelons) sans affecter ni le titre en
   :math:`\text{P}_2\text{O}_5` (``52,56 %``), ni le rendement d'attaque, et
   avec un impact négligeable sur la charge du condenseur ``C-1``
   (``16,212`` vs ``16,214 MW``/échelon).
2. **Compromis stœchiométrique sur ``S2`` (``H2SO4``)** : le débit nominal de
   ``164,0 t/h`` équilibre la consommation de ``CaCO3`` (``R2``) et de
   ``Ca3(PO4)2`` (``R1`` à 95 %). Un défaut de ``H2SO4`` réduit directement la
   précipitation du gypse et le rendement en :math:`\text{P}_2\text{O}_5`, tandis
   qu'un excès augmente la teneur en acide sulfurique libre dans ``S11`` et
   ``S19``.
3. **Compromis lavage / concentration sur ``S7``** : une augmentation du débit
   d'eau de lavage ``S7`` (200,4 t/h au nominal) dilue l'acide faible ``S11``
   et accroît la charge d'évaporation en Section B ; inversement, une réduction
   excessive de ``S7`` dans une unité industrielle dégrade le lavage du gâteau
   de gypse et augmente les pertes en :math:`\text{P}_2\text{O}_5` soluble.

Limites du modèle et extrapolation industrielle
-----------------------------------------------

- **Fractions de séparation constantes** : ``FC-1``, ``SEP-1`` et ``SEP-2``
  utilisent des coefficients de partage empiriques fixes ; l'effet réel de la
  quantité d'eau de lavage ``S7`` sur la récupération du :math:`\text{P}_2\text{O}_5`
  imprégné dans le gâteau ne peut être prédit sans loi expérimentale de
  filtration.
- **Propriétés thermodynamiques simplifiées de l'acide** : capacités
  thermiques constantes en Section B (``2,95`` et ``2,20 kJ/(kg·K)``) et
  absence de chaleur de concentration et d'élévation du point d'ébullition
  (EPE) corrélée à la teneur en :math:`\text{P}_2\text{O}_5`.
- **Risques industriels hors domaine nominal** : une dérive thermique
  au-delà de 80–85 °C en Section A ou un fort excès sulfurique favorisent la
  formation d'hémihydrate ou l'enrobage des grains de phosphate par du gypse,
  dégradant la filtrabilité.
