Conclusion et perspectives
==========================

Bilan face aux objectifs initiaux
---------------------------------

L'étude menée a permis de modéliser, simuler et valider l'intégration complète
d'une unité d'acide phosphorique par voie humide (procédé dihydrate, Sections A
et B) sous **DWSIM** et **Python**, accompagnée d'une interface graphique
interactive **Streamlit** (**PMP SimPro**) :

- **Bilans matière complets et fermeture** : au régime nominal, la Section A
  traite **699,90 t/h** d'entrées (``S1 + S2 + S7``) pour **699,90 t/h** de
  sorties (écart numérique de ``0,0044 t/h``), en formant **284,24 t/h** de
  gypse (``S4``) et **201,10 t/h** d'acide faible à **28,03 % P₂O₅** (``S11``),
  avec un rendement global en :math:`\text{P}_2\text{O}_5` de **86,35 %**
  (pertes au gâteau ``S9`` : **8,91 t/h**).
- **Concentration sous vide (4 échelons)** : la Section B produit
  **107,26 t/h** d'acide concentré à **52,56 % P₂O₅** (``S19 × 4``) en
  évaporant **93,85 t/h** d'eau (``S17 × 4``) sous ``0,101 bar`` à ``83,05 °C``.
- **Convergence et validation croisée** : les boucles de recyclage ``REC-1``
  et ``S21`` convergent chacune en **3 itérations** sous une tolérance relative
  :math:`< 10^{-6}` via l'accélération de Wegstein. La comparaison entre
  **Python** et **DWSIM** montre des écarts inférieurs à **0,15 %** sur les 8
  indicateurs de validation.
- **Optimisation énergétique** : l'activation du préchauffeur ``HX-1`` sur les
  condensats de ``H-1`` (118 → 80 °C) porte ``S15`` à **76,24 °C** et réduit la
  consommation de vapeur vive 3 bar de **26,51 à 24,74 t/h/échelon** (soit
  **7,09 t/h** économisés sur les 4 échelons, **-6,68 %**).

Limites identifiées
-------------------

1. Modélisation macroscopique des séparateurs ``FC-1``, ``SEP-1``, ``SEP-2`` et
   de l'évaporateur ``EV-1`` par fractions de séparation imposées (non
   prédictive en dehors du voisinage nominal).
2. Absence de modèle thermodynamique électrolytique (Pitzer/eNRTL) pour
   l'élévation du point d'ébullition (EPE), la chaleur de concentration de
   :math:`\text{H}_3\text{PO}_4` et la solubilité réelle du gypse.
3. Absence de bilan de population cristalline (nucléation, croissance, taille
   moyenne des cristaux de gypse).

Perspectives d'amélioration
---------------------------

- **Thermodynamique électrolytique** : intégrer une corrélation d'EPE et
  d'enthalpie massique des solutions :math:`\text{H}_3\text{PO}_4\text{–H}_2\text{SO}_4\text{–H}_2\text{O}`
  en fonction de la température et de la teneur en :math:`\text{P}_2\text{O}_5`
  pour remplacer les :math:`C_p` constants de la Section B.
- **Modèle physique de filtration et flash** : remplacer les coefficients fixes
  de ``SEP-1`` par une loi d'humidité résiduelle et de lavage du gâteau
  (taux de lavage) et coupler ``FC-1`` à un équilibre liquide-vapeur sous vide.
- **Critère de cristallisation** : ajouter un estimateur de sursaturation et de
  temps de séjour en ``R-1`` pour relier la température et le taux de solides à
  la filtrabilité du phosphogypse.
- **Archivage DWSIM** : déposer le fichier natif ``.dwxmz`` finalisé dans
  ``DWSIM/`` et enrichir ``Resultats/comparaison.csv`` avec le scénario
  ``HX-1`` activé simulé sous DWSIM.
