Raccourcis clavier
==================

Raccourcis par défaut
---------------------

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Touche
     - Action
   * - :kbd:`D`
     - Méthode :doc:`methods/digitize`
   * - :kbd:`H`
     - Méthode :doc:`Ajouter un anneau <methods/rings>`
   * - :kbd:`F`
     - Méthode :doc:`Remplir un anneau <methods/rings>`
   * - :kbd:`R`
     - Méthode :doc:`methods/reshape`
   * - :kbd:`O`
     - Méthode :doc:`methods/split`
   * - :kbd:`N`
     - Méthode :doc:`methods/points`
   * - :kbd:`Ctrl` (maintenu) + clic
     - Nœud anguleux
   * - **Retour arrière**
     - Retirer le dernier nœud (ou annuler la fermeture lisse en cours d'ajustement)
   * - :kbd:`Échap`
     - Abandonner la forme en cours
   * - :kbd:`V`
     - Afficher / masquer les sommets du tracé
   * - :kbd:`P`
     - Ouvrir les paramètres
   * - :kbd:`²`
     - Ouvrir l'onglet *Paramètres*
   * - :kbd:`Maj` + :kbd:`²`
     - Ouvrir l'onglet *Raccourcis*

Actions à la souris (non modifiables) :

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Souris
     - Action
   * - Clic gauche
     - Poser un nœud
   * - Clic droit
     - Terminer la forme (voir :doc:`finishing`)
   * - Double-clic sur le premier point
     - Fermeture lisse (accrochage et auto-accrochage actifs)

Raccourcis de QGIS utiles pendant le dessin : :kbd:`S` active l'accrochage,
:kbd:`T` le traçage, :kbd:`Ctrl` + :kbd:`Z` annule la dernière modification de la couche.

Modifier les raccourcis
-----------------------

Ouvrez les paramètres, onglet *Raccourcis*.

.. image:: ../_static/img/settings_shortcuts_fr.png
   :alt: Onglet des raccourcis

Cliquez dans le champ d'une action et tapez la combinaison voulue. Le bouton
d'effacement (croix) retire le raccourci.

* Le groupe **Numérisation** accepte une **touche de modification seule**
  (:kbd:`Ctrl`, :kbd:`Maj`, :kbd:`Alt`), utile pour le nœud anguleux qui se
  maintient pendant le clic. Ce n'est pas possible pour les autres groupes.
* Si la combinaison est déjà utilisée par QGIS ou par une autre action du plugin,
  une fenêtre propose de la **réattribuer**.
* :kbd:`Ctrl+A`, :kbd:`Ctrl+C`, :kbd:`Ctrl+V`, :kbd:`Ctrl+X`, :kbd:`Ctrl+Z` et
  :kbd:`Ctrl+Y` sont réservés ; :kbd:`Méta` et :kbd:`AltGr` sont refusés.
* :guilabel:`Annuler` remet les raccourcis tels qu'ils étaient à l'ouverture.

Les actions du plugin apparaissent aussi dans
:menuselection:`Préférences --> Raccourcis clavier` de QGIS (cherchez
« CatmullDigitize ») : une modification faite là est reprise dans cet onglet.
