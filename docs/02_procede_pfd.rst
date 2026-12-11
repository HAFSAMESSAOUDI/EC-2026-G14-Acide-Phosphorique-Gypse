Étapes de production et PFD
===========================

Description du procédé (Sections A et B)
----------------------------------------

Le schéma de procédé (PFD) complet regroupe deux sections fonctionnelles
couplées sur le même flowsheet, en cohérence avec la numérotation DWSIM et le
modèle Python :

Section A — Attaque, cristallisation, flash et filtration
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

1. **Mélange initial (``MIX-1``)** : mélange adiabatique de la pulpe de roche
   phosphatée ``S1`` (333,00 t/h, 25 °C), de l'acide sulfurique concentré
   ``S2`` (166,50 t/h, 60 °C) et du filtrat recyclé ``S13`` (550,50 t/h, 65 °C)
   pour former la bouillie d'alimentation ``S3`` (1050,00 t/h, 51,52 °C).
2. **Réacteur d'attaque et de cristallisation (``R-1`` / DWSIM ``RCONV-1``)** :
   fonctionne en régime isotherme à **78,0 °C** et **1,013 bar**. La
   neutralisation complète des carbonates (``CaCO3``, :math:`X = 100\,\%`)
   précède l'attaque du phosphate tricalcique (``Ca3(PO4)2``, :math:`X = 95\,\%`),
   formant **284,24 t/h** de gypse (``CaSO4·2H2O``) et **14,99 t/h** de
   :math:`\text{CO}_2` dans ``S4`` (1050,00 t/h). Le courant énergétique ``E1``
   évacue la puissance nette (``-36,64 MW``, dont ``Q_rxn = -54,86 MW``).
3. **Refroidisseur flash sous vide (``FC-1`` / DWSIM ``CS-1`` + ``CL-1``)** :
   opère à **75,0 °C** sous **0,380 bar**. Il évacue 100 % du :math:`\text{CO}_2`
   et vaporise 11,18 % de l'eau vers le courant gazeux ``S6`` (65,01 t/h),
   abaissant la température de la bouillie ``S5`` (984,98 t/h, 33,03 % de
   solides) avant lavage.
4. **Lavage du gâteau (``MIX-2`` / DWSIM ``MIX-3``)** : dilution de ``S5`` par
   l'eau de lavage ``S7`` (200,40 t/h à 60 °C) pour donner ``S8`` (1185,38 t/h,
   72,46 °C).
5. **Filtration (``SEP-1`` / DWSIM ``CS-2``)** : sépare à **65,0 °C** 100 % des
   solides (gypse, silice, phosphate résiduel) vers le gâteau ``S9`` (433,78 t/h,
   75,01 % de solides) et le filtrat liquide clair ``S10`` (751,60 t/h).
6. **Répartition et boucle de recyclage (``SEP-2`` / DWSIM ``CS-3`` et ``REC-1``)** :
   divise ``S10`` entre l'acide faible produit ``S11`` (**201,10 t/h**,
   **28,03 % P₂O₅**, **38,69 % H₃PO₄**) dirigé vers la concentration et le
   recyclage ``S12`` (550,50 t/h), bouclé sur ``S13`` via l'opérateur ``R-1``.

Section B — Concentration sous vide (1 échelon sur 4 en parallèle)
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

L'acide faible ``S11`` (201,10 t/h) est réparti équitablement sur **4 échelons
parallèles** (alimentation ``S14`` = **50,28 t/h** par échelon à 50,0 °C) :

1. **Préchauffage optionnel (``HX-1``)** : échangeur tubulaire récupérant la
   chaleur sensible des condensats de ``H-1`` (118 °C → 80 °C) pour réchauffer
   ``S14`` vers ``S15`` (76,72 °C lorsque ``HX-1`` est activé, sinon 50,0 °C).
2. **Mélange de circulation (``MIX-3`` / DWSIM ``MIX-4``)** : mélange ``S15``
   avec le débit massif recyclé ``S21`` (**13 133,00 t/h**, 85,10 °C) pour
   former ``S16`` (13 183,28 t/h, 84,92 °C).
3. **Évaporateur sous vide (``EV-1`` / DWSIM ``CS-4``)** : évapore sous
   **0,101 bar** 77,3 % de l'eau apportée par ``S14``, produisant la vapeur
   ``S17`` (**23,46 t/h** à 83,05 °C, soit **93,85 t/h** sur 4 échelons) et
   concentrant l'acide à **52,56 % P₂O₅** (**72,54 % H₃PO₄**).
4. **Soutirage produit (``Splitter`` / DWSIM ``SPL-1``)** : soutire la
   production nette d'acide concentré ``S19`` (**26,81 t/h/échelon**, soit
   **107,26 t/h** au total) et renvoie ``S18`` (13 133,00 t/h) dans la boucle.
5. **Réchauffage vapeur (``H-1`` / DWSIM ``HT-1``)** : le réchauffeur ``H-1``
   reçoit directement la boucle ``S18`` à **83,05 °C** et la ramène à
   **85,10 °C** (``S21``) grâce à la vapeur saturée à 3 bar
   (**26,51 t/h/échelon** sans ``HX-1``, **16,42 MW**).
6. **Condenseur sous vide (``C-1`` / DWSIM ``CL-2``)** : condense totalement
   ``S17`` sous **0,101 bar** jusqu'à **40,0 °C** (``S_cond_C1`` = 23,46 t/h)
   par eau de mer (:math:`\Delta T = 10\text{ K}`, **1 459 t/h/échelon**,
   ``-16,21 MW``).

Schémas du procédé (PFD)
------------------------

.. figure:: _static/flowsheet_dwsim_ab.png
   :alt: Flowsheet DWSIM annoté des Sections A et B
   :width: 100%

   Flowsheet DWSIM annoté distinguant la zone de cristallisation du gypse
   (Section A, repères 1 à 4) et la zone d'évaporation / concentration sous vide
   (Section B, repères 5 à 8).

.. figure:: _static/pfd_dynamique.png
   :alt: PFD complet généré par Python avec débits, températures et courants d'énergie
   :width: 100%

   PFD généré automatiquement depuis la simulation Python (scénario nominal sans
   ``HX-1``) avec débits massiques, températures et flux énergétiques ``E1``–``E12``.

Tableau des courants (scénario nominal sans HX-1)
-------------------------------------------------

.. list-table:: Bilan complet des courants matière (Sections A et B, 1 échelon)
   :header-rows: 1
   :widths: 10 8 9 9 12 10 10 10 22

   * - Flux
     - Sect.
     - T (°C)
     - P (bar)
     - Débit (t/h)
     - % H₃PO₄
     - % P₂O₅
     - % Sol.
     - État & rôle principal
   * - ``S1``
     - A
     - 25,00
     - 1,013
     - 333,000
     - 0,00
     - 0,00
     - 63,27
     - Pulpe solide-liquide (roche phosphatée)
   * - ``S2``
     - A
     - 60,00
     - 1,013
     - 166,500
     - 0,00
     - 0,00
     - 0,00
     - Liquide (acide sulfurique 98,5 %)
   * - ``S3``
     - A
     - 51,52
     - 1,013
     - 1050,000
     - 16,17
     - 11,72
     - 20,07
     - Bouillie entrée réacteur ``R-1``
   * - ``S4``
     - A
     - 78,00
     - 1,013
     - 1049,996
     - 24,33
     - 17,62
     - 30,99
     - Bouillie + gaz sortie ``R-1`` (284,24 t/h gypse)
   * - ``S5``
     - A
     - 75,00
     - 0,380
     - 984,982
     - 25,93
     - 18,79
     - 33,03
     - Bouillie refroidie pied de ``FC-1``
   * - ``S6``
     - A
     - 75,00
     - 0,380
     - 65,014
     - 0,00
     - 0,00
     - 0,00
     - Gaz/vapeur tête de ``FC-1`` (14,99 t/h CO₂)
   * - ``S7``
     - A
     - 60,00
     - 1,013
     - 200,400
     - 0,00
     - 0,00
     - 0,00
     - Liquide (eau de lavage)
   * - ``S8``
     - A
     - 72,46
     - 1,013
     - 1185,382
     - 21,55
     - 15,61
     - 27,45
     - Bouillie lavée entrée ``SEP-1``
   * - ``S9``
     - A
     - 65,00
     - 1,013
     - 433,779
     - 1,80
     - 1,30
     - 75,01
     - Gâteau humide (gypse + SiO₂ + pertes P₂O₅)
   * - ``S10``
     - A
     - 65,00
     - 1,013
     - 751,603
     - 32,95
     - 23,87
     - 0,00
     - Liquide (filtrat clair sortie ``SEP-1``)
   * - ``S11``
     - A
     - 65,00
     - 1,013
     - 201,102
     - 38,69
     - 28,03
     - 0,00
     - Liquide (acide faible 28 % P₂O₅ produit)
   * - ``S12``
     - A
     - 65,00
     - 1,013
     - 550,500
     - 30,85
     - 22,35
     - 0,00
     - Liquide (retour boucle ``REC-1``)
   * - ``S13``
     - A
     - 65,00
     - 1,013
     - 550,500
     - 30,85
     - 22,35
     - 0,00
     - Liquide (recyclage convergé vers ``MIX-1``)
   * - ``S14``
     - B
     - 50,00
     - 1,013
     - 50,276
     - 38,69
     - 28,03
     - 0,00
     - Liquide (alimentation 1 échelon = ``S11/4``)
   * - ``S15``
     - B
     - 50,00
     - 1,013
     - 50,276
     - 38,69
     - 28,03
     - 0,00
     - Liquide sortie ``HX-1`` (76,72 °C si ``HX-1`` actif)
   * - ``S16``
     - B
     - 84,92
     - 0,101
     - 13183,276
     - 72,41
     - 52,46
     - 0,00
     - Liquide mélange entrée ``EV-1``
   * - ``S17``
     - B
     - 83,05
     - 0,101
     - 23,462
     - 0,00
     - 0,00
     - 0,00
     - Vapeur d'eau évaporée (93,85 t/h sur 4 éch.)
   * - ``S18``
     - B
     - 83,05
     - 0,101
     - 13133,000
     - 72,54
     - 52,56
     - 0,00
     - Liquide (circulation vers ``H-1``)
   * - ``S19``
     - B
     - 83,05
     - 0,101
     - 26,814
     - 72,54
     - 52,56
     - 0,00
     - Liquide (acide concentré 52,5 % ; 107,26 t/h total)
   * - ``S21``
     - B
     - 85,10
     - 0,101
     - 13133,000
     - 72,54
     - 52,56
     - 0,00
     - Liquide chaud boucle ``S21`` vers ``MIX-3``
   * - ``S_cond_C1``
     - B
     - 40,00
     - 0,101
     - 23,462
     - 0,00
     - 0,00
     - 0,00
     - Liquide condensat sous vide sortie ``C-1``
