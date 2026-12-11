Développement et simulation avec Python
=======================================

Architecture modulaire du code
------------------------------

Le cœur de simulation Python est entièrement découplé de l'interface graphique et
regroupé dans le dossier ``Python/`` :

.. list-table:: Architecture des modules Python
   :header-rows: 1
   :widths: 22 78

   * - Fichier
     - Responsabilités principales
   * - ``Python/data.py``
     - Constantes physiques, liste des 8 composés, masses molaires, enthalpies standard de formation :math:`\Delta H_f^\circ`, stœchiométries ``R1``/``R2``, débits d'alimentation (``S1``, ``S2``, ``S7``), paramètres opératoires (``ParametresSectionA``, ``ParametresSectionB``, ``ParametresSolveur``) et repères PMP.
   * - ``Python/blocks.py``
     - Classe ``Flux``, appels thermodynamiques **CoolProp** (avec repli ``IAPWS97``), modèles unitaires (``melangeur``, ``reacteur_attaque``, ``separateur_composants``, ``prechauffeur_hx1``, ``evaporateur_ev1``, ``diviseur_circulation``, ``rechauffeur_h1``, ``condenseur_c1``) et solveur ``resoudre_wegstein``.
   * - ``Python/flowsheet_A.py``
     - Fonction ``executer_section_A`` résolvant la boucle ``REC-1`` (``S13 = S12``) et calculant le rendement en :math:`\text{P}_2\text{O}_5` et les pertes au gâteau ``S9``.
   * - ``Python/flowsheet_B.py``
     - Fonction ``executer_section_B`` résolvant la boucle de circulation ``S21`` d'un échelon sur 4 (avec ou sans ``HX-1``) et extrapolant les débits totaux.
   * - ``Python/validation.py``
     - Fonctions ``construire_tableau_flux`` (``S1`` à ``S21`` + ``S_cond_C1``) et ``construire_tableau_validation``.
   * - ``Python/tests/test_simulation.py``
     - Suite de 8 tests ``pytest`` vérifiant les bilans matière de chaque bloc, la convergence Wegstein, les écarts < 1 % et les cas limites de réactif limitant.

Dépendances et commandes d'exécution
------------------------------------

Les versions exactes des bibliothèques utilisées sont fixées dans
``Python/requirements.txt`` : ``CoolProp==8.1.0``, ``numpy==2.4.6``,
``scipy==1.17.1``, ``pandas==3.0.3``, ``matplotlib==3.10.9``,
``openpyxl==3.1.5``, ``pillow==12.2.0``, ``pytest==9.2.0`` et
``streamlit==1.58.0``.

.. code-block:: powershell

   # Installation des dépendances
   python -m pip install -r Python/requirements.txt

   # Exécution de la suite de tests automatisés (8 tests)
   python -m pytest Python/tests/test_simulation.py

Correspondance entre équations et fonctions
-------------------------------------------

.. list-table:: Correspondance modèle mathématique ↔ implémentation Python
   :header-rows: 1
   :widths: 30 34 36

   * - Équation / opération
     - Fonction Python (``Python/blocks.py``)
     - Grandeurs retournées
   * - Bilan mélangeur adiabatique
     - ``melangeur``
     - ``Flux`` sortie pondéré en :math:`\dot{m} C_p`
   * - Réacteur ``R-1`` (R2 puis R1)
     - ``reacteur_attaque``
     - ``S4``, :math:`\xi_1, \xi_2`, réactifs limitants, :math:`Q_{\text{rxn}}`
   * - Séparateurs ``FC-1``, ``SEP-1``, ``SEP-2``
     - ``separateur_composants``
     - Flux tête et pied à conservation exacte par espèce
   * - Préchauffeur ``HX-1`` (CoolProp)
     - ``prechauffeur_hx1``
     - ``S15``, :math:`T_{S15}`, :math:`Q_{\text{HX1}}`
   * - Évaporateur ``EV-1`` (CoolProp)
     - ``evaporateur_ev1``
     - ``S17``, liquide, :math:`T_{\text{ev}}`, :math:`Q_{\text{evap}}`
   * - Réchauffeur ``H-1`` & condenseur ``C-1``
     - ``rechauffeur_h1``, ``condenseur_c1``
     - Débits vapeur 3 bar, eau de mer, :math:`Q_{H1}`, :math:`Q_{C1}`
   * - Accélération de Wegstein
     - ``resoudre_wegstein``
     - Vecteur convergé, historique d'erreur, booléen

Extrait du solveur de Wegstein (``Python/blocks.py``)
-----------------------------------------------------

.. literalinclude:: ../Python/blocks.py
   :language: python
   :lines: 603-677
   :linenos:

Contrôles de fermeture, cohérence et convergence
------------------------------------------------

- **Fermeture des bilans matière** : en Section A, le bilan global entrées
  (``699,900 t/h``) vs sorties (``699,896 t/h``) présente un micro-écart de
  ``0,0044 t/h`` (:math:`< 0{,}001\,\%`), dû uniquement à l'arrondi des masses
  molaires de référence. Tous les séparateurs et mélangeurs conservent chaque
  espèce à :math:`10^{-6}\text{ kg/h}` près.
- **Cohérence physique** : la fonction ``_avancement_reaction_limitant`` empêche
  tout débit négatif même en fort déficit de ``H2SO4`` (testé à ``90 t/h``), et
  les valeurs de sortie de ``resoudre_wegstein`` sont bornées par ``np.maximum(x_next, 0.0)``.
- **Convergence rapide** : sous la tolérance relative :math:`10^{-6}`, la boucle
  ``REC-1`` converge en **3 itérations** (erreur finale :math:`1{,}08 \times 10^{-14}`)
  et la boucle ``S21`` en **3 itérations** (:math:`5{,}65 \times 10^{-13}` sans
  ``HX-1`` et :math:`5{,}92 \times 10^{-13}` avec ``HX-1``).

.. figure:: _static/convergence_wegstein.png
   :alt: Courbes de convergence Wegstein pour les Sections A et B
   :width: 100%

   Historique de décroissance de l'erreur relative pour la boucle ``REC-1``
   (Section A) et la boucle de circulation ``S21`` (Section B).
