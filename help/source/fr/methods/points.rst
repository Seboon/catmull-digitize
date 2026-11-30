Points le long de la courbe
===========================

*Raccourci :* :kbd:`N` — *couche de points en édition.*

Dessinez une courbe : au clic droit, un point est créé **tous les n mètres**
(unités de la carte) le long de la partie validée.

.. list-table::
   :widths: 50 50
   :class: pairs

   * - .. figure:: ../../_static/img/points_before.png
          :width: 100%

          Avant : les futurs points (cercles) s'affichent pendant le dessin.
     - .. figure:: ../../_static/img/points_after.png
          :width: 100%

          Après : les points sont créés à intervalle régulier.

* Le premier et le dernier point de la courbe sont toujours créés ; sur une
  forme fermée, le point de départ n'est pas doublé.
* L'espacement se règle dans :doc:`../settings` (« Espacement des points le long
  de la courbe ») et s'applique en direct ; ce réglage n'est actif que lorsque la
  couche active est une couche de points.
* Tous les points sont créés en une seule opération : un :kbd:`Ctrl` + :kbd:`Z`
  les annule tous. Le formulaire d'attributs ne s'ouvre pas ; les champs prennent
  leurs valeurs par défaut.

.. tip::

   Cette méthode convient bien au **piquetage** ou à l'implantation de points
   réguliers le long d'un axe. Utilisez un projet en système projeté (mètres) :
   dans un SCR géographique, l'espacement serait exprimé en degrés.
