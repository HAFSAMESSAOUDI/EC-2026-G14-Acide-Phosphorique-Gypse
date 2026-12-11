Présentation et contexte industriel
===================================

Sujet attribué
--------------

Intégration de la cristallisation du gypse et de la concentration par évaporation
dans la production d’acide phosphorique par voie humide.

Présentation du produit et usages industriels
---------------------------------------------

L'acide phosphorique (:math:`\text{H}_3\text{PO}_4`) est l'un des principaux
produits intermédiaires de l'industrie chimique minérale. Dans le secteur des
phosphates, il est majoritairement produit par **voie humide** selon le **procédé
dihydrate**, qui consiste à attaquer une roche phosphatée par de l'acide
sulfurique concentré en précipitant le calcium sous forme de sulfate de calcium
dihydraté (gypse, :math:`\text{CaSO}_4\cdot 2\text{H}_2\text{O}`).

Dans l'industrie, la concentration de l'acide phosphorique est exprimée en
équivalent pentoxyde de phosphore (:math:`\text{P}_2\text{O}_5`) selon la
relation stœchiométrique massique :

.. math::

   \%\,\text{P}_2\text{O}_5 = \%\,\text{H}_3\text{PO}_4 \times \frac{M(\text{P}_2\text{O}_5)}{2\,M(\text{H}_3\text{PO}_4)}
   = \%\,\text{H}_3\text{PO}_4 \times \frac{142}{196}

On distingue principalement deux qualités produites au sein de l'unité étudiée :

- **Acide faible (~28 % P₂O₅, soit ~38,7 % H₃PO₄)** : obtenu directement après
  attaque, refroidissement flash et filtration (flux ``S11``). Il sert
  d'alimentation intermédiaire à l'unité de concentration ou à certaines
  fabrications d'engrais simples.
- **Acide marchand concentré (~52,5 % P₂O₅, soit ~72,4 % H₃PO₄)** : obtenu après
  concentration par évaporation sous vide (flux ``S19``). Ce grade constitue la
  base de la fabrication des engrais phosphatés à haute teneur (DAP, MAP, TSP)
  et de dérivés chimiques ou alimentaires après purification complémentaire.

Matières premières et sous-produits
-----------------------------------

L'atelier étudié traite une pulpe de roche phosphatée par de l'acide sulfurique
concentré et de l'eau de lavage du gâteau de filtration :

.. list-table:: Courants d'alimentation nominaux de l'unité (Section A)
   :header-rows: 1
   :widths: 12 28 16 14 30

   * - Flux
     - Nature du courant
     - Conditions
     - Débit total
     - Composition nominale
   * - ``S1``
     - Pulpe de roche phosphatée
     - 25,0 °C ; 1,013 bar
     - 333,00 t/h
     - ``Ca3(PO4)2`` : 142,6 t/h ; ``CaCO3`` : 34,1 t/h ; ``SiO2`` : 34,0 t/h ; ``H2O`` : 122,3 t/h
   * - ``S2``
     - Acide sulfurique concentré
     - 60,0 °C ; 1,013 bar
     - 166,50 t/h
     - ``H2SO4`` : 164,0 t/h ; ``H2O`` : 2,5 t/h
   * - ``S7``
     - Eau de lavage du gâteau
     - 60,0 °C ; 1,013 bar
     - 200,40 t/h
     - ``H2O`` : 200,4 t/h

Les réactions principales mises en jeu dans le réacteur d'attaque ``R-1`` à 78 °C
sont :

.. math::

   \text{Ca}_3(\text{PO}_4)_2 + 3\,\text{H}_2\text{SO}_4 + 6\,\text{H}_2\text{O}
   &\longrightarrow 2\,\text{H}_3\text{PO}_4 + 3\,\text{CaSO}_4\cdot 2\text{H}_2\text{O}\downarrow
   \quad (R_1,\; X = 95\,\%) \\
   \text{CaCO}_3 + \text{H}_2\text{SO}_4 + \text{H}_2\text{O}
   &\longrightarrow \text{CaSO}_4\cdot 2\text{H}_2\text{O}\downarrow + \text{CO}_2\uparrow
   \quad (R_2,\; X = 100\,\%)

Le procédé génère un sous-produit solide majoritaire, le **phosphogypse**
(``CaSO4·2H2O``, **284,24 t/h** formés), évacué sous forme de gâteau humide
(flux ``S9``) avec la silice inerte et les pertes résiduelles en :math:`\text{P}_2\text{O}_5`,
ainsi qu'un effluent gazeux ``S6`` contenant le :math:`\text{CO}_2` dégagé
(**14,99 t/h**) et de la vapeur d'eau issue du refroidisseur flash.

Enjeux industriels
------------------

L'intégration des sections de cristallisation et de concentration répond à quatre
enjeux industriels majeurs :

1. **Rendement chimique et filtrabilité du gypse** : le maintien de l'attaque
   en régime dihydrate à **78 °C** et la régulation du taux de solides dans la
   bouillie (~33 % en ``S5`` via la boucle de recyclage ``REC-1``) assurent la
   croissance de cristaux de gypse filtrables et limitent les pertes de
   :math:`\text{P}_2\text{O}_5` (soluble et inattaqué) dans le gâteau ``S9``
   (**8,91 t/h** pour un rendement global en :math:`\text{P}_2\text{O}_5` de
   **86,35 %**).
2. **Maîtrise thermique de l'attaque et dégazage** : les deux réactions étant
   fortement exothermiques (:math:`Q_{\text{rxn}} \approx -54{,}86\text{ MW}` dans
   ``R-1``), un refroidisseur flash sous vide (``FC-1``, 75 °C, 0,38 bar)
   permet d'évacuer le :math:`\text{CO}_2` et de refroidir la bouillie avant
   lavage et filtration.
3. **Efficacité énergétique de la concentration sous vide** : la concentration de
   28 % à 52,5 % :math:`\text{P}_2\text{O}_5` nécessite d'importantes quantités de
   vapeur de chauffe à 3 bar dans ``H-1`` (~26,03 t/h par échelon sans
   récupération) et d'eau de mer au condenseur ``C-1`` (~1 459 t/h par échelon).
   L'intégration thermique via le préchauffeur ``HX-1`` (récupération sur les
   condensats de ``H-1`` refroidis de 118 °C à 80 °C) permet de réduire la
   consommation de vapeur vive d'environ **1,8 t/h par échelon**.
4. **Contrôle de l'encrassement en concentration** : le recyclage à très fort
   débit dans la boucle de circulation de la Section B (**13 133 t/h par
   échelon**) limite les sursaturations locales et la précipitation de sels dans
   l'échangeur ``H-1``.

Périmètre du procédé et objectifs quantifiés
--------------------------------------------

Périmètre étudié
~~~~~~~~~~~~~~~~

Le procédé complet est structuré en deux sections couplées (flux ``S1`` à
``S21`` et condensat ``S_cond_C1``) :

- **Section A — Attaque, cristallisation, flash et filtration** : mélangeur
  ``MIX-1``, réacteur isotherme ``R-1`` (78 °C), refroidisseur flash ``FC-1``
  (75 °C, 0,38 bar), mélangeur de lavage ``MIX-2``, filtre ``SEP-1`` (65 °C),
  diviseur ``SEP-2`` et boucle de recyclage ``REC-1`` (``S12 = S13``).
- **Section B — Concentration sous vide (4 échelons parallèles)** : préchauffeur
  optionnel ``HX-1``, mélangeur ``MIX-3``, évaporateur sous vide ``EV-1``
  (0,101 bar, ~83 °C), séparateur produit/circulation ``Splitter``, réchauffeur vapeur
  ``H-1`` (vapeur 3 bar) et condenseur barométrique/à eau de mer ``C-1`` (40 °C).

Objectifs quantifiés de l'étude
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

- Établir les bilans matière et énergie complets des Sections A et B avec
  fermeture du bilan global Section A à **699,90 t/h**.
- Produire **~201,10 t/h** d'acide faible à **~28,03 % P₂O₅** (``S11``) et
  **~107,26 t/h** d'acide concentré à **~52,56 % P₂O₅** sur 4 échelons
  (``S19 × 4``), en évaporant **~93,85 t/h** d'eau (``S17 × 4``).
- Résoudre les boucles de recyclage (``REC-1`` et boucle de circulation ``S21``)
  par accélération de **Wegstein** sous une tolérance relative :math:`< 10^{-6}`.
- Valider les grandeurs clés du modèle Python face à la simulation **DWSIM** et
  aux repères industriels **PMP** (écart relatif inférieur à **1 %** sur les
  débits principaux) et quantifier le gain énergétique du couplage ``HX-1``.
- Développer une interface interactive (**Streamlit**) permettant le
  pilotage des paramètres, la visualisation du flowsheet, la validation DWSIM et l'export des bilans.

Sources des données et statut méthodologique
--------------------------------------------

Afin de garantir la transparence scientifique du rapport, les paramètres utilisés
dans les simulations DWSIM et Python sont classés en trois catégories :

.. list-table:: Distinction des sources de données et hypothèses du projet
   :header-rows: 1
   :widths: 26 32 42

   * - Catégorie
     - Exemples dans l'étude
     - Portée et limites
   * - **Données industrielles / repères de référence (base PMP & DWSIM)**
     - Débits d'alimentation (``S1``, ``S2``, ``S7``), débits cibles de gypse (~281 t/h), acide 28 % (~201,2 t/h), acide 52,5 % (105,8 à 110,3 t/h), vapeur 3 bar (28 à 31 t/h/échelon), économie ``HX-1`` (~1,8 t/h/échelon) et résultats du flowsheet DWSIM de référence.
     - Fournissent les ordres de grandeur industriels et la base de validation croisée (écarts < 1 % sur les bilans matière).
   * - **Données bibliographiques et thermodynamiques**
     - Masses molaires, enthalpies standard de formation à 25 °C (:math:`\Delta H_f^\circ`) et capacités thermiques moyennes issues des tables **NIST/JANAF** ; enthalpies eau/vapeur calculées via **CoolProp**.
     - Données physiques reproductibles permettant de calculer rigoureusement les chaleurs de réaction, de vaporisation et de condensation.
   * - **Hypothèses pédagogiques et simplifications**
     - Roche modélisée sans impuretés fluorées (:math:`\text{HF}`, :math:`\text{SiF}_4`) ni métaux ; conversions fixes dans ``R-1`` (95 % / 100 %) ; fractions de séparation empiriques fixées dans ``FC-1``, ``SEP-1`` et ``SEP-2`` ; taux d'évaporation fixé à 77,3 % dans ``EV-1`` ; :math:`C_p` constants en Section B (2,95 et 2,20 kJ/(kg·K)) ; chaleur de concentration de :math:`\text{H}_3\text{PO}_4` négligée et :math:`\Delta T = 10\text{ K}` sur l'eau de mer en ``C-1``.
     - Reproduisent fidèlement le bilan nominal mais ne prédisent pas les équilibres solide-liquide réels, la cinétique cristalline ni la filtrabilité lors de fortes extrapolations.
