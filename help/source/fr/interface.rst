L'interface
===========

Barre d'outils
--------------

Après l'installation, une barre d'outils **CatmullDigitize** apparaît. Si elle
n'est pas visible, affichez-la par un clic droit sur une zone de barres d'outils.

.. image:: ../_static/img/toolbar.png
   :alt: Barre d'outils du plugin

De gauche à droite :

* le **bouton de l'outil**, avec un menu pour choisir la méthode ;
* :guilabel:`Afficher/masquer les sommets` du tracé en cours (:kbd:`V`) ;
* :guilabel:`Paramètres` du plugin (:kbd:`P`), voir :doc:`settings`.

L'aide s'ouvre depuis le menu :menuselection:`Aide`, sous-menu des extensions
(entrée **Catmull-Digitize**), et depuis l'onglet :guilabel:`À propos` des paramètres.

Choisir une méthode
-------------------

Cliquez sur la flèche du bouton de l'outil pour choisir la méthode, ou utilisez
son raccourci. Le bouton garde la dernière méthode choisie.

.. image:: ../_static/img/menu_fr.png
   :alt: Menu des méthodes

Une méthode n'est disponible que si elle a un sens pour la couche courante :

.. list-table::
   :header-rows: 1
   :widths: 30 12 58

   * - Méthode
     - Raccourci
     - Disponible si…
   * - :doc:`methods/digitize`
     - :kbd:`D`
     - couche de lignes ou de polygones en édition
   * - :doc:`Ajouter un anneau <methods/rings>`
     - :kbd:`H`
     - couche de polygones en édition contenant au moins une géométrie
   * - :doc:`Remplir un anneau <methods/rings>`
     - :kbd:`F`
     - couche de polygones en édition contenant au moins une géométrie
   * - :doc:`methods/reshape`
     - :kbd:`R`
     - couche de lignes ou de polygones en édition contenant au moins une géométrie
   * - :doc:`methods/split`
     - :kbd:`O`
     - couche de lignes ou de polygones en édition contenant au moins une géométrie
   * - :doc:`methods/points`
     - :kbd:`N`
     - couche de points en édition

Si la méthode choisie devient indisponible (changement de couche, suppression de
toutes les entités), l'outil passe sur une méthode disponible.

.. note::

   Pour *Ajouter un anneau*, *Remodeler* et *Diviser* : si des entités sont
   **sélectionnées**, seules celles-ci sont modifiées. Sinon, toutes les entités
   touchées par le tracé le sont.
