Références bibliographiques
===========================

Les sources suivantes ont été effectivement utilisées pour l'établissement des
données du procédé, les bases théoriques, la simulation des flowsheets et le
développement des outils numériques du projet :

1. **Données industrielles de référence (PMP)** :
   *PFE Pakistan Maroc Phosphore (PMP)* — rapport de Projet de Fin d'Études
   utilisé comme base de données industrielles et repères opératoires du
   procédé dihydrate (``VALEURS_ATTENDUES``, ``ATTENDUS_FLUX_A`` et
   ``ATTENDUS_SECTION_B`` dans ``Python/data.py``, et repères PMP dans
   ``GUI/pages/validation.py``).

2. **Théorie du procédé dihydrate** :
   *Dossier dihydrate — Article de Mathias et Mendez* *(consulté en extraits
   seulement)*, utilisé pour les aspects théoriques de l'attaque de la roche
   phosphatée, de la cristallisation du gypse (:math:`\text{CaSO}_4\cdot 2\text{H}_2\text{O}`)
   et de la concentration de l'acide phosphorique.

3. **Complément de simulation** :
   *Document PDF « Simulation Acide Phosphorique »*, utilisé en complément
   pour la structuration des sections A et B, les conditions opératoires et la
   mise en place des bilans de simulation.

4. **Données thermochimiques (masses molaires, ΔHf°, Cp)** :
   *National Institute of Standards and Technology (NIST)* — *NIST Chemistry
   WebBook / JANAF Thermochemical Tables*, utilisé pour les enthalpies standard
   de formation à 25 °C (``ENTHALPIES_FORMATION_KJ_MOL`` dans ``Python/data.py``)
   et les capacités thermiques massiques moyennes (``CP_COMPOSES_GUI`` dans
   ``GUI/core.py``).
   URL : https://webbook.nist.gov/chemistry/

5. **Propriétés thermodynamiques eau / vapeur (IAPWS-95 / IAPWS-IF97)** :
   Bell, I. H., Wronski, J., Quoilin, S., & Lemort, V. (2014). *Pure and
   Pseudo-pure Fluid Thermophysical Property Evaluation and the Open-Source
   Thermophysical Property Library CoolProp*. Industrial & Engineering Chemistry
   Research, utilisé via ``CoolProp==8.1.0`` dans ``Python/blocks.py`` pour les
   enthalpies liquides et vapeur en ``FC-1``, ``HX-1``, ``EV-1``, ``H-1`` et
   ``C-1``.
   URL : https://coolprop.org/

6. **Simulateur de procédés chimiques (référence flowsheet)** :
   *DWSIM — Open-Source Chemical Process Simulator* (version **9.0.5.0**),
   utilisé pour la modélisation de référence du flowsheet
   (``DWSIM/PROJET_DACIDE_PHOSPHORIQUe5_backup.dwxmz``) et la comparaison
   croisée dans ``GUI/pages/validation.py`` et ``Resultats/comparaison.csv``.
   URL : https://dwsim.org/

7. **Cadre pédagogique du module** :
   *Catalogue du module Évaporation et Cristallisation 2026 (EC-2026-G14)*.
   URL : https://github.com/HAFSAMESSAOUDI/Evaporation-Cristallisation-2026

8. **Bibliothèques Python et interface graphique** :
   *Streamlit* (interface multipage ``GUI/app.py``), *NumPy*, *SciPy*,
   *Pandas*, *Matplotlib*, *OpenPyXL* et *Pytest* (``Python/requirements.txt``).
   URL : https://docs.streamlit.io/
