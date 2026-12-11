Interface graphique et utilisation
==================================

Choix de l'outil et architecture
--------------------------------

L'interface graphique **PMP SimPro** est développée avec **Streamlit**
(``GUI/app.py`` et pages modulaires dans ``GUI/pages/``). Ce choix est justifié
par l'intégration directe avec les modules de calcul ``Python/`` sans couche
API intermédiaire, le recalcul réactif des bilans et graphiques à chaque
modification de paramètre, ainsi que le support natif des tableaux ``pandas`` et
de l'export Excel (``openpyxl``).

Le thème visuel sombre bleu nuit et orange est configuré dans
``GUI/.streamlit/config.toml`` et ``GUI/style.py``. Les graphiques Matplotlib et
les schémas PNG sont rendus en base64 inline via ``render_image_inline`` et
``render_pyplot_inline`` (``GUI/core.py``) pour garantir un affichage fiable sur
tous les navigateurs avec Streamlit 1.58.0.

Écrans de l'application
-----------------------

1. **Accueil** (``GUI/pages/accueil.py``) : bandeau de présentation, quatre
   cartes KPI (gypse ``S4``, acide 28 % ``S11``, acide 52,5 %, rendement
   :math:`\text{P}_2\text{O}_5`) et boutons d'accès rapide aux modules.
2. **Flux (S1 à S21)** (``GUI/pages/tableau_de_bord.py``) : synthèse des débits
   massiques, températures, pressions et teneurs pour tous les courants.
3. **Paramètres** (``GUI/pages/parametres.py``) : accès centralisé aux
   paramètres opératoires (synchronisés avec la barre latérale).
4. **Flowsheet A** (``GUI/pages/flowsheet_a.py``) : indicateurs Section A, bilan
   énergétique détaillé (``R-1``, ``FC-1``, ``SEP-1``, ``SEP-2``), tableaux des
   flux et énergies (``E1``–``E5``), image DWSIM annotée et schéma dynamique.
5. **Flowsheet B** (``GUI/pages/flowsheet_b.py``) : indicateurs Section B (4
   échelons), bilan énergétique (``HX-1``, ``EV-1``, ``H-1``, ``C-1``),
   tableaux et schémas A/B.
6. **Validation PMP / DWSIM** (``GUI/pages/validation.py``) : tableau comparatif
   en temps réel entre les valeurs calculées par Python, les résultats **DWSIM**
   et les repères industriels **PMP** (statut ``OK`` si ``|écart| < 1 %``).
7. **Convergence** (``GUI/pages/convergence.py``) : courbes semi-logarithmiques
   et tableaux d'itérations Wegstein pour ``REC-1`` et ``S21``.
8. **Export & À propos** (``GUI/pages/export_a_propos.py``) : téléchargement du
   classeur ``bilan_acide_phosphorique_PMP.xlsx`` (onglets ``Flux_S1_S21``,
   ``Energie_Blocs``, ``Validation``, ``Parametres``).
9. **Abstract** (``GUI/pages/abstract.py``) : fiche détaillée des réactions,
    matières premières et équipements.

Entrées, unités et plages admissibles
-------------------------------------

.. list-table:: Paramètres configurables dans la barre latérale (``GUI/core.py``)
   :header-rows: 1
   :widths: 40 12 28 20

   * - Paramètre
     - Unité
     - Plage admissible (pas)
     - Valeur nominale
   * - Conversion ``R1`` (``Ca3(PO4)2``)
     - ``%``
     - ``75,0`` – ``100,0`` (0,5)
     - ``95,0``
   * - Conversion ``R2`` (``CaCO3``)
     - ``%``
     - ``80,0`` – ``100,0`` (0,5)
     - ``100,0``
   * - Débit ``H2SO4`` dans ``S2``
     - ``t/h``
     - ``80,0`` – ``240,0`` (1,0)
     - ``164,0``
   * - Eau de lavage ``S7``
     - ``t/h``
     - ``100,0`` – ``320,0`` (1,0)
     - ``200,4``
   * - ``FC-1`` : fraction ``H2O`` vers ``S6``
     - ``%``
     - ``5,0`` – ``25,0`` (0,1)
     - ``11,18``
   * - ``SEP-1`` : ``H3PO4`` / ``H2SO4`` / ``H2O`` vers ``S9``
     - ``%``
     - ``0,5–10`` / ``0,5–10`` / ``5–30``
     - ``3,05`` / ``2,78`` / ``16,80``
   * - ``SEP-2`` : ``H3PO4`` / ``H2SO4`` / ``H2O`` vers ``S11``
     - ``%``
     - ``15–50`` / ``15–50`` / ``10–45``
     - ``31,42`` / ``28,60`` / ``24,41``
   * - Préchauffeur ``HX-1``
     - Booléen
     - ``Désactivé`` / ``Activé``
     - ``Désactivé``

Lancement local, scénario d'utilisation et hébergement
------------------------------------------------------

.. code-block:: powershell

   # Installation des dépendances
   python -m pip install -r Python/requirements.txt

   # Lancement de l'interface Streamlit
   python -m streamlit run GUI/app.py

**Scénario type d'utilisation :**

1. Lancer l'application et consulter **Accueil** et **Flowsheet A** avec les
   paramètres nominaux par défaut (``S11 = 201,10 t/h`` à ``28,03 % P2O5``).
2. Ouvrir **Validation PMP** (``/validation``) pour vérifier la concordance
   avec les 8 grandeurs DWSIM (tous les écarts < 0,15 %, statut ``OK``).
3. Activer l'interrupteur **Activer le préchauffeur HX-1** dans la barre
   latérale puis ouvrir **Flowsheet B** pour observer la montée de ``T(S15)``
   de ``50,00 °C`` à ``76,72 °C`` et la baisse de vapeur ``H-1`` de
   ``26,51 t/h`` à ``24,74 t/h`` par échelon.
4. Exporter le classeur complet depuis **Export & À propos**.

.. note::

   **Limite d'hébergement** : GitHub Pages héberge uniquement la documentation
   statique Sphinx (HTML/CSS/images). L'application Streamlit nécessitant un
   processus serveur Python actif, elle s'exécute localement sur
   ``http://localhost:8501`` (ou sur un hébergeur Python dédié tel que
   Streamlit Community Cloud, non configuré pour ce dépôt).
