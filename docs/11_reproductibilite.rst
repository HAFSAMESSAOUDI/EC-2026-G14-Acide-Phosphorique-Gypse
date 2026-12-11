Reproduction du travail
=======================

Environnement logiciel et fichiers requis
-----------------------------------------

- **DWSIM** : version **9.0.5.0** (Classic UI), fichier ``DWSIM/PROJET_DACIDE_PHOSPHORIQUe5_backup.dwxmz``.
- **Python** : version 3.11+ (exécuté et testé sous **Python 3.14.6**).
- **Dépendances Python / GUI** (``Python/requirements.txt``) :
  ``CoolProp==8.1.0``, ``matplotlib==3.10.9``, ``numpy==2.4.6``,
  ``openpyxl==3.1.5``, ``pandas==3.0.3``, ``pillow==12.2.0``,
  ``pytest==9.2.0``, ``scipy==1.17.1``, ``streamlit==1.58.0``.
- **Documentation Sphinx** (``docs/requirements.txt``) : ``Sphinx==9.1.0``.
- **Fichiers principaux** :
  ``Python/data.py``, ``Python/blocks.py``, ``Python/flowsheet_A.py``,
  ``Python/flowsheet_B.py``, ``Python/validation.py``,
  ``Python/tests/test_simulation.py``, ``GUI/app.py``, ``GUI/core.py``,
  ``GUI/pages/*.py``, ``Resultats/comparaison.csv`` et ``docs/*.rst``.

Paramètres et scénario nominal reproductible
--------------------------------------------

- **Unités internes** : ``kg/h``, ``°C``, ``bar`` (absolus), ``kJ/kg``,
  ``kJ/(kg·K)``, ``kW`` (affichage en ``t/h`` et ``MW``).
- **Alimentation nominale Section A** : ``S1 = 333,0 t/h`` (25 °C),
  ``S2 = 166,5 t/h`` (60 °C, dont ``164,0 t/h H2SO4``), ``S7 = 200,4 t/h``
  (60 °C) ; ``R1 = 95 %``, ``R2 = 100 %``, tolérance Wegstein ``< 1e-6``.
- **Scénarios Section B (4 échelons)** : ``HX-1`` désactivé (nominal) puis
  ``HX-1`` activé (récupération sur condensats ``H-1`` 118 → 80 °C).

Ordre d'exécution pour reproduire l'étude complète
--------------------------------------------------

1. **Simulation DWSIM** : ouvrir le flowsheet DWSIM ``DWSIM/PROJET_DACIDE_PHOSPHORIQUe5_backup.dwxmz`` sous **DWSIM 9.0.5.0** (Classic UI, paquet ``NRTL``, système d'unités ``SI_ENG``), vérifier les débits d'alimentation (``S1``, ``S2``, ``S7``) et exécuter la convergence des boucles ``R-1`` et ``R-2``.
2. **Installation des dépendances Python** :

   .. code-block:: powershell

      python -m pip install -r Python/requirements.txt

3. **Vérification des tests unitaires Python** (8 tests de bilans, convergence
   Wegstein, concordance < 1 % et énergie) :

   .. code-block:: powershell

      python -m pytest Python/tests/test_simulation.py

4. **Lancement de l'interface graphique Streamlit** (``http://localhost:8501``) :

   .. code-block:: powershell

      python -m streamlit run GUI/app.py

   Depuis l'interface, consulter **Flowsheet A**, **Flowsheet B**, **Validation PMP**,
   **Convergence** et télécharger le classeur Excel depuis **Export & À propos**.
5. **Construction de la documentation Sphinx** (contrôle strict ``-n -W``
   identique à la CI GitHub Actions) :

   .. code-block:: powershell

      python -m pip install -r docs/requirements.txt
      python -m sphinx -n -W --keep-going -b html docs docs/_build/html

Auteurs, répartition du travail et traçabilité Git
--------------------------------------------------

- **Étudiants (Groupe 14 — EC 2026)** :

  - **Mouhieddine Fatima** ; **Assiya Elkhayati** ; **Safia Boudraa** —
    modélisation du procédé (DWSIM & Python), développement de l'interface
    Streamlit **PMP SimPro**, validation croisée et rédaction de la
    documentation scientifique Sphinx.
- **Encadrement** : ``HAFSAMESSAOUDI`` (dépôt GitHub
  ``EC-2026-G14-Acide-Phosphorique-Gypse``).
- **Référence Git des résultats initiaux** : branche ``main``, dernier commit
  historique ``f0c7db2`` (*Ajout des flowsheets DWSIM et comparaison des
  simulations*), complété par l'intégration de la validation DWSIM et de la
  documentation Sphinx complète.
