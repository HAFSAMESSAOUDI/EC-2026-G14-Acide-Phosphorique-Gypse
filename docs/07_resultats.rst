Résultats et comparaison DWSIM/Python
=====================================

Indicateurs retenus et comparaison DWSIM / Python
-------------------------------------------------

La comparaison entre la simulation **DWSIM** de référence et le modèle
**Python** porte sur un scénario nominal commun (alimentations ``S1 = 333,0 t/h``,
``S2 = 166,5 t/h``, ``S7 = 200,4 t/h``, conversions ``R1 = 95 %`` / ``R2 = 100 %``,
``HX-1`` désactivé). Les indicateurs couvrent la productivité (gypse ``S4``,
acide faible ``S11``, acide concentré ``S19``), l'évaporation d'eau (``S17``),
la pureté (titre :math:`\text{P}_2\text{O}_5` de ``S11``), les pertes au gâteau
(``S9``), le rendement chimique en :math:`\text{P}_2\text{O}_5` et la fermeture
du bilan global.

.. csv-table:: Comparaison des résultats DWSIM et Python (scénario nominal)
   :file: ../Resultats/comparaison.csv
   :header-rows: 1
   :widths: 16 22 8 11 11 10 10 12

Résultats énergétiques et impact du préchauffeur HX-1
-----------------------------------------------------

Section A — Puissances thermiques par bloc
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. list-table:: Bilans énergétiques des équipements de la Section A (``E1``–``E5``)
   :header-rows: 1
   :widths: 16 14 16 16 38

   * - Bloc (DWSIM)
     - Courant
     - Puissance (kW)
     - Puissance (MW)
     - Interprétation physique
   * - ``R-1`` (``RCONV-1``)
     - ``E1``
     - ``-36 643,1``
     - ``-36,643``
     - ``Q_rxn = -54 855,3 kW`` ; ``ΔH_sens (51,5→78 °C) = +18 212,2 kW``
   * - ``FC-1`` (``CS-1``)
     - ``E2``
     - ``-2 175,4``
     - ``-2,175``
     - Refroidissement sensible 78→75 °C (latente flash ``S6`` = ``+32 244,2 kW``)
   * - ``SEP-1`` (``CS-2``)
     - ``E4``
     - ``-6 691,4``
     - ``-6,691``
     - Refroidissement bouillie lors de la filtration (72,5→65,0 °C)
   * - ``SEP-2`` (``CS-3``)
     - ``E5``
     - ``0,0``
     - ``0,000``
     - Séparation isotherme à 65,0 °C

Section B — Comparaison sans et avec préchauffage HX-1
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. list-table:: Bilans de la Section B (1 échelon / 4 et total 4 échelons)
   :header-rows: 1
   :widths: 36 14 25 25

   * - Grandeur
     - Unité
     - Sans ``HX-1`` (nominal)
     - Avec ``HX-1`` activé
   * - Température ``S15`` (entrée boucle)
     - °C
     - ``50,00``
     - ``76,72``
   * - Température évaporation ``EV-1``
     - °C
     - ``83,05``
     - ``83,19``
   * - Puissance récupérée ``HX-1`` / éch.
     - MW
     - ``0,000``
     - ``1,101`` (4,403 MW sur 4 éch.)
   * - Puissance chauffe ``H-1`` / éch. (``E7``)
     - MW
     - ``16,418`` (65,672 total)
     - ``15,321`` (61,284 total)
   * - Débit vapeur 3 bar ``H-1`` / échelon
     - t/h
     - ``26,511``
     - ``24,739`` (**-1,772 t/h/éch.**)
   * - Débit vapeur 3 bar total (4 échelons)
     - t/h
     - ``106,043``
     - ``98,956`` (**-7,087 t/h**, soit **-6,68 %**)
   * - Puissance condenseur ``C-1`` / éch. (``E8``)
     - MW
     - ``-16,212``
     - ``-16,214``
   * - Eau de mer ``C-1`` / échelon (ΔT = 10 K)
     - t/h
     - ``1 459,1``
     - ``1 459,2``

.. figure:: _static/convergence_wegstein.png
   :alt: Convergence des boucles de recyclage Wegstein
   :width: 100%

   Convergence rapide (< 10⁻⁶ en 3 itérations) des boucles ``REC-1`` et ``S21``
   sous Python.

Discussion des écarts et limites de comparaison
-----------------------------------------------

- **Écarts matière Python vs DWSIM (< 0,15 %)** : les écarts sur le gypse
  (``-0,004 %``), l'acide 28 % (``+0,004 %``), les pertes ``S9`` (``-0,07 %``),
  le rendement :math:`\text{P}_2\text{O}_5` (``+0,06 %``) et le bilan global
  (``+0,001 %``) proviennent exclusivement des légères différences de masses
  molaires internes et de l'arrondi des fractions de séparation. Sur l'acide
  concentré ``S19`` (``+0,13 %``) et l'eau évaporée ``S17`` (``-0,05 %``), la
  différence résulte de la propagation du débit exact de ``S11`` (201,102 vs
  201,111 t/h).
- **Écart sur la vapeur de chauffe ``H-1`` vs calcul manuel PMP** : le modèle
  Python couplé à **CoolProp** calcule ``26,51 t/h/échelon`` (sans ``HX-1``)
  contre ``26,9 t/h`` dans le bilan manuel simplifié (et ``28–31 t/h`` dans le
  repère industriel PMP). Cet écart (~1,4 %) s'explique par : (1) l'absence de
  chaleur de dilution/concentration de :math:`\text{H}_3\text{PO}_4` dans le
  modèle idéal, (2) l'enthalpie de vaporisation exacte à 0,101 bar et 83 °C
  sous CoolProp (``2307 kJ/kg`` vs ``2392 kJ/kg``), et (3) le
  sous-refroidissement des condensats à 118 °C (``Δh = 2229 kJ/kg``).
- **Limite méthodologique** : l'accord étroit entre DWSIM et Python confirme la
  cohérence mathématique des bilans et de la résolution numérique, mais **ne
  constitue pas une validation expérimentale** des phénomènes cinétiques et
  électrolytiques réels (qui nécessiteraient des essais usine).
