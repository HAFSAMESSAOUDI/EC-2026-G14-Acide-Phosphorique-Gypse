Simulation du procédé avec DWSIM
================================

Fichier natif, version et environnement thermodynamique
-------------------------------------------------------

La simulation DWSIM complète est archivée dans le dépôt sous
``DWSIM/PROJET_DACIDE_PHOSPHORIQUe5_backup.dwxmz`` (archive compressée
contenant le flowsheet XML et la base SQLite des composés personnalisés).

- **Version DWSIM** : **9.0.5.0** (interface Classic UI, Windows 10).
- **Système d'unités** : ``SI_ENG`` (``DWSIM.SharedClasses.SystemsOfUnits.SI_ENG`` :
  températures en °C/K, pressions en bar, débits en t/h et kg/s, puissances en kW).
- **Composés chimiques (8 espèces)** : ``Water`` et ``Carbon dioxide`` issus de
  la base **ChemSep** ; ``Phosphoric acid``, ``Sulfuric acid``, ``Gypsum``,
  ``Calcium carbonate``, ``Silicon dioxide`` et ``Tricalcium phosphate`` définis
  comme **composés utilisateurs (``User``)** embarqués dans la base du fichier
  ``.dwxmz`` (avec ``IsSolid = false`` pour les espèces solides afin d'assurer
  leur transit dans les séparateurs de composés).
- **Paquet thermodynamique et solubilité** : **NRTL**
  (``NRTLPropertyPackage``, ``UseHenryConstants = true``) avec **0 paramètre
  d'interaction binaire** et sans table de solubilité électrolytique.

.. figure:: _static/flowsheet_dwsim_ab.png
   :alt: Flowsheet DWSIM complet des Sections A et B
   :width: 100%

   Flowsheet DWSIM de l'unité complète : zone de cristallisation du gypse
   (Section A) et zone d'évaporation / concentration sous vide (Section B).

Correspondance des équipements DWSIM et Python
----------------------------------------------

.. list-table:: Table de correspondance des blocs entre DWSIM et le modèle Python
   :header-rows: 1
   :widths: 10 18 16 16 40

   * - Sect.
     - Bloc DWSIM (type)
     - Bloc Python
     - Courant énergie
     - Rôle et spécification DWSIM
   * - A
     - ``MIX-1`` (``Mixer``)
     - ``MIX-1``
     - — (adiabatique)
     - Mélange ``S1`` (333,0 t/h), ``S2`` (166,5 t/h) et ``S13`` → ``S3``
   * - A
     - ``RCONV-1`` (``Reactor_Conversion``)
     - ``R-1``
     - ``E1``
     - Réactions ``R2`` (100 % sur ``CaCO3``) et ``R1`` (95 % sur ``Ca3(PO4)2``), ``T_out = 348,15 K`` (75 °C) → ``S4``
   * - A
     - ``CS-1`` + ``CL-1`` (``ComponentSeparator`` + ``Cooler``)
     - ``FC-1``
     - ``E2`` / ``E3``
     - Séparation ``CO2``/vapeur (``S6``) et bouillie (``S5``), ``CL-1`` à ``348,15 K`` (75 °C)
   * - A
     - ``MIX-2``, ``MIX-3`` (``Mixer``)
     - ``MIX-2``
     - — (adiabatique)
     - Mélange réactionnel et ajout d'eau de lavage ``S7`` (200,4 t/h) → ``S8``
   * - A
     - ``CS-2`` (``ComponentSeparator``)
     - ``SEP-1``
     - ``E4``
     - Séparation solide/liquide : gâteau ``S9`` et filtrat ``S10``
   * - A
     - ``CS-3`` (``ComponentSeparator``)
     - ``SEP-2``
     - ``E5``
     - Partage filtrat : acide 28 % P₂O₅ ``S11`` (201,111 t/h) et recyclage ``S12``
   * - A
     - ``R-1`` (``Recycle``)
     - ``REC-1``
     - —
     - Boucle ``S12 → S13`` (substitution successive, max 50 itérations)
   * - B
     - ``CL-4`` + ``HX-1`` (``Cooler`` + ``HeatExchanger``)
     - ``HX-1``
     - ``E12`` / ``E_HX1``
     - ``CL-4`` à ``323,15 K`` (50 °C) puis préchauffeur ``HX-1`` (``CalcTempColdOut``)
   * - B
     - ``MIX-4`` (``Mixer``)
     - ``MIX-3``
     - — (adiabatique)
     - Mélange ``S15`` + boucle de circulation ``S21`` → ``S16``
   * - B
     - ``CS-4`` (``ComponentSeparator``)
     - ``EV-1``
     - ``E6``
     - Séparation de l'eau évaporée ``S17`` (93,800 t/h sur 4 échelons)
   * - B
     - ``CL-3`` + ``SPL-1`` (``Cooler`` + ``Splitter``)
     - ``Splitter``
     - ``E9``
     - ``CL-3`` à ``356,15 K`` (83 °C) et soutirage produit 52,5 % P₂O₅ ``S19`` (107,400 t/h total) / ``S18``
   * - B
     - ``HT-1`` (``Heater``)
     - ``H-1``
     - ``E10`` / ``E7``
     - Réchauffage de la boucle vers ``S21b`` à ``358,25 K`` (85,1 °C)
   * - B
     - ``CL-2`` (``Cooler``)
     - ``C-1``
     - ``E8``
     - Condensation des buées ``S17`` à ``313,15 K`` (40 °C) → ``CONDENSAT40°``
   * - B
     - ``R-2`` (``Recycle``)
     - Boucle ``S21``
     - —
     - Fermeture de la boucle de circulation sous vide (max 50 itérations)

Solveur, convergence et étapes de reproduction
----------------------------------------------

- **Solveur et convergence** : le flowsheet active ``SimultaneousAdjustSolverEnabled``
  et ``ForceObjectSolving``, avec des tolérances globales de bilan matière et
  d'énergie de ``0,01`` (1 %). Les deux blocs ``Recycle`` (``R-1`` et ``R-2``)
  utilisent la substitution successive directe (``AccelerationMethod = None``,
  ``MaximumIterations = 50``) avec pour critères : température ``0,1``, pression
  ``0,1``, débit massique ``0,01``, fraction vapeur ``0,01``, enthalpie ``1``,
  entropie ``0,01`` et composition ``0,001``.
- **Reproduction pas à pas** :

  1. Ouvrir **DWSIM 9.0.5.0** (Classic UI) et charger
     ``DWSIM/PROJET_DACIDE_PHOSPHORIQUe5_backup.dwxmz``.
  2. Vérifier les alimentations nominales ``S1`` (``333,0 t/h``), ``S2``
     (``166,5 t/h``) et ``S7`` (``200,4 t/h``).
  3. Lancer *Solve Flowsheet* et consulter les courants ``S4``, ``S11``,
     ``S17``, ``S19`` et les énergies ``E1``–``E12``.

Distinction des calculs et limites du modèle DWSIM
--------------------------------------------------

- **Opérations simulées directement vs calibrées** : les mélangeurs, réactions
  stœchiométriques (``RCONV-1``), échangeurs thermiques (``CL-1..4``, ``HT-1``,
  ``HX-1``) et boucles de recyclage sont résolus directement par DWSIM. En
  revanche, la séparation flash ``CS-1``, la filtration du gypse ``CS-2``, le
  partage ``CS-3`` et l'évaporation ``CS-4`` sont traités par des
  ``ComponentSeparator`` à fractions de partage imposées (spécifications
  externes issues du bilan de référence PMP).
- **Limites pour électrolytes et cristallisation** : le modèle **NRTL** sans
  paramètres d'interaction ni dissociation ionique ne représente pas la
  thermodynamique réelle des électrolytes concentrés
  (:math:`\text{H}_3\text{PO}_4\text{–H}_2\text{SO}_4\text{–H}_2\text{O}`) ni la
  solubilité/cinétique de cristallisation du phosphogypse. Les opérations
  ``CS-1`` à ``CS-4`` reproduisent fidèlement le bilan matière nominal (écarts
  < 0,15 % avec Python), mais ne doivent pas être assimilées à une
  cristallisation solide-liquide ou à un flash électrolytique prédictifs.
