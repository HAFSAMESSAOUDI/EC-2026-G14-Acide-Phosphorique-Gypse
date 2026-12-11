Modélisation mathématique et thermodynamique
============================================

Hypothèses, régime et variables
-------------------------------

Le modèle simule le procédé en **régime stationnaire** (sans accumulation). Les
calculs internes emploient les unités SI pratiques suivantes : débits massiques
:math:`\dot{m}_i` en :math:`\mathrm{kg\,h^{-1}}` (convertis en :math:`\mathrm{t\,h^{-1}}`
et :math:`\mathrm{kg\,s^{-1}}` pour les bilans thermiques), température :math:`T`
en :math:`^\circ\mathrm{C}`, pression :math:`P` en :math:`\mathrm{bar}` absolus,
enthalpie massique :math:`h` en :math:`\mathrm{kJ\,kg^{-1}}`, capacité thermique
:math:`C_p` en :math:`\mathrm{kJ\,kg^{-1}\,K^{-1}}` et puissance :math:`\dot{Q}`
en :math:`\mathrm{kW}` (ou :math:`\mathrm{MW}`).

Les espèces chimiques prises en compte sont :math:`\text{H}_2\text{O}`,
:math:`\text{H}_2\text{SO}_4`, :math:`\text{H}_3\text{PO}_4`, :math:`\text{CO}_2`,
:math:`\text{Ca}_3(\text{PO}_4)_2`, :math:`\text{CaCO}_3`,
:math:`\text{CaSO}_4\cdot 2\text{H}_2\text{O}` et :math:`\text{SiO}_2`.

Bilans de matière et d'énergie
------------------------------

Bilan global et par espèce sans réaction
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Pour tout équipement stationnaire (mélangeur ``MIX``, séparateur ``SEP``,
diviseur ``Splitter``), la conservation de chaque espèce :math:`c` s'écrit :

.. math::
   :label: bilan_global

   \sum_{\text{entrées}} \dot{m}_{c,\text{in}} - \sum_{\text{sorties}} \dot{m}_{c,\text{out}} = 0

Dans les séparateurs à fractions massiques imposées (:math:`f_c \in [0, 1]` vers
la tête), les courants de tête et de pied vérifient exactement :math:`\dot{m}_{c,\text{tête}} = f_c\,\dot{m}_{c,\text{in}}`
et :math:`\dot{m}_{c,\text{pied}} = (1 - f_c)\,\dot{m}_{c,\text{in}}`.

Réacteur d'attaque ``R-1`` (stœchiométrie et thermique)
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Dans ``R-1`` (isotherme à :math:`78\,^\circ\mathrm{C}`), les avancements molaires
:math:`\xi_2` (neutralisation du carbonate) puis :math:`\xi_1` (attaque du
phosphate) sont calculés sur le réactif limitant :

.. math::

   \xi_k = X_k \min_{\nu_{k,c} < 0} \left(\frac{\dot{n}_c^{\text{dispo}}}{|\nu_{k,c}|}\right),
   \qquad
   \dot{n}_c^{\text{out}} = \dot{n}_c^{\text{in}} + \sum_{k \in \{2, 1\}} \nu_{k,c}\,\xi_k

avec :math:`X_2 = 1{,}00` et :math:`X_1 = 0{,}95` au nominal. La puissance
thermique de réaction à :math:`25\,^\circ\mathrm{C}` est évaluée à partir des
enthalpies standard de formation :math:`\Delta H_f^\circ` (tables NIST/JANAF) :

.. math::

   \Delta H_{r,k}^\circ = \sum_c \nu_{k,c}\,\Delta H_{f,c}^\circ, \qquad
   \dot{Q}_{\text{rxn}} = \frac{\xi_1 \Delta H_{r,1}^\circ + \xi_2 \Delta H_{r,2}^\circ}{3600}

En incluant la variation d'enthalpie sensible :math:`\Delta \dot{H}_{\text{sens}}`
entre ``S3`` (51,52 °C) et ``S4`` (78,00 °C), la charge thermique nette ``E1``
vaut :math:`\dot{Q}_{\text{net}} = \dot{Q}_{\text{rxn}} + \Delta \dot{H}_{\text{sens}} = -36{,}64\text{ MW}`.

Section B : évaporation, chauffage et condensation
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

- **Préchauffeur ``HX-1``** : s'il est activé, la chaleur cédée par les
  condensats de ``H-1`` refroidis de :math:`118\,^\circ\mathrm{C}` à
  :math:`80\,^\circ\mathrm{C}` sous :math:`3\text{ bar}` élève la température de
  ``S14`` :

  .. math::

     \dot{Q}_{\text{HX1}} = \dot{m}_{\text{cond}}\left[h_{\text{liq}}(118\,^\circ\mathrm{C}, 3\text{ bar}) - h_{\text{liq}}(80\,^\circ\mathrm{C}, 3\text{ bar})\right]
     = \dot{m}_{S14}\,C_{p,\text{dil}}\,(T_{S15} - T_{S14})

- **Évaporateur ``EV-1``** : le débit évaporé ``S17`` est fixé à
  :math:`\dot{m}_{S17} = 0{,}773\,\dot{m}_{\text{H}_2\text{O}, S14}`. Un bilan
  enthalpique adiabatique résout itérativement la température de sortie :math:`T_{\text{ev}}`
  (:math:`\approx 83{,}05\,^\circ\mathrm{C}` sous :math:`0{,}101\text{ bar}`) :

  .. math::

     \dot{m}_{S16}\,C_{p,\text{conc}}\,(T_{S16} - T_{\text{ev}}) =
     \dot{m}_{S17}\left[h_{\text{vap}}(T_{\text{ev}}, P_{\text{ev}}) - h_{\text{liq}}(T_{\text{ev}}, P_{\text{atm}})\right]

- **Réchauffeur ``H-1`` et condenseur ``C-1``** :

  .. math::

     \dot{m}_{\text{vap}, H1} = \frac{\dot{m}_{S18}\,C_{p,\text{conc}}\,(T_{S21} - T_{S18})}
     {h_{\text{vap}}^{\text{sat}}(3\text{ bar}) - h_{\text{liq}}(118\,^\circ\mathrm{C}, 3\text{ bar})},
     \qquad
     \dot{m}_{\text{mer}, C1} = \frac{\dot{m}_{S17}\left[h_{\text{vap}}(T_{\text{ev}}, P_{\text{ev}}) - h_{\text{liq}}(40\,^\circ\mathrm{C}, P_{\text{ev}})\right]}
     {C_{p,\text{mer}}\,\Delta T_{\text{mer}}}

Équilibres de phases, thermodynamique et cristallisation
--------------------------------------------------------

Propriétés de l'eau et de la vapeur (CoolProp)
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Les enthalpies de l'eau liquide et de la vapeur d'eau en ``FC-1``, ``HX-1``,
``EV-1``, ``H-1`` et ``C-1`` sont calculées avec l'équation d'état de
référence IAPWS-95 via **CoolProp** (avec repli sur ``IAPWS97`` si absent). Pour
la vapeur de chauffe à 3 bar (:math:`T_{\text{sat}} = 133{,}5\,^\circ\mathrm{C}`),
le sous-refroidissement des condensats à :math:`118\,^\circ\mathrm{C}` donne
:math:`\Delta h = 2229\text{ kJ\,kg}^{-1}` (contre :math:`2392\text{ kJ\,kg}^{-1}`
utilisé dans un calcul simplifié à saturation basse pression).

Thermodynamique des solutions d'acide phosphorique et cristallisation du gypse
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

- **Hydrates du sulfate de calcium** : selon la température et la teneur en
  :math:`\text{P}_2\text{O}_5`, le sulfate de calcium cristallise sous forme
  dihydrate (:math:`\text{CaSO}_4\cdot 2\text{H}_2\text{O}`, gypse),
  hémihydrate (:math:`\text{CaSO}_4\cdot 0{,}5\text{H}_2\text{O}`) ou anhydrite.
  À **78 °C** et **~28 % P₂O₅** (Section A), le domaine opératoire se situe
  dans la zone de stabilité du **dihydrate**, garantissant la précipitation de
  :math:`\text{CaSO}_4\cdot 2\text{H}_2\text{O}` sans déshydratation.
- **Sursaturation, nucléation et croissance** : dans le procédé industriel, la
  sursaturation relative :math:`\sigma = (C - C_{\text{eq}})/C_{\text{eq}}`
  doit être maintenue modérée (par contrôle du taux de solides à ~33 % grâce au
  recyclage ``REC-1`` et au refroidissement flash ``FC-1``) afin de favoriser la
  **croissance** de gros cristaux filtrables plutôt qu'une nucléation excessive.
- **Domaine de validité du modèle retenu** : le présent modèle macroscopique
  n'intègre ni loi cinétique de nucléation/croissance (granulométrie), ni
  modèle électrolytique d'activité (Pitzer/eNRTL) pour la solubilité du gypse
  et la chaleur de concentration de :math:`\text{H}_3\text{PO}_4`. Il repose
  sur des conversions et fractions de séparation empiriques calibrées sur le
  point nominal (valables au voisinage du régime dihydrate nominal, mais non
  extrapolables à la transition hémihydrate ou à des variations extrêmes de
  filtrabilité).

Résolution numérique des boucles de recyclage (Wegstein)
--------------------------------------------------------

Les boucles ``REC-1`` (``S13 = S12``, 8 espèces) et ``S21`` (5 variables :
:math:`\dot{m}_{\text{H}_2\text{O}}, \dot{m}_{\text{H}_2\text{SO}_4}, \dot{m}_{\text{H}_3\text{PO}_4}, T_{21}, \dot{m}_{\text{vap},H1}`)
sont résolues comme des systèmes de point fixe :math:`\mathbf{x} = \mathbf{g}(\mathbf{x})`
par substitution successive accélérée de **Wegstein** bornée
(:math:`q_i \in [-1000,\, 0{,}5]`, tolérance relative :math:`< 10^{-6}`) :

.. math::

   s_i^{(k)} = \frac{g_i^{(k)} - g_i^{(k-1)}}{x_i^{(k)} - x_i^{(k-1)}}, \qquad
   q_i^{(k)} = \mathrm{clip}\!\left(\frac{s_i^{(k)}}{s_i^{(k)} - 1},\; q_{\min},\; q_{\max}\right), \qquad
   x_i^{(k+1)} = q_i^{(k)} x_i^{(k)} + \left(1 - q_i^{(k)}\right) g_i^{(k)}
