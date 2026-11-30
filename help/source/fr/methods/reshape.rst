Remodeler
=========

*Raccourci :* :kbd:`R` — *couche de lignes ou de polygones en édition contenant au moins une géométrie.*

Dessinez une ligne qui **traverse la limite** de l'entité au moins deux fois
(ou qui part et finit sur une ligne) : la partie comprise entre les deux
intersections est remplacée par votre tracé. Sur une couche de polygones,
le tracé est dessiné comme une ligne.

.. list-table::
   :widths: 50 50
   :class: pairs

   * - .. figure:: ../../_static/img/reshape_before.png
          :width: 100%

          Avant : la ligne sort du polygone puis y revient.
     - .. figure:: ../../_static/img/reshape_after.png
          :width: 100%

          Après : le polygone suit la nouvelle limite.

* Si des entités sont sélectionnées, seules celles-ci sont modifiées.
* Rappel : la ligne s'arrête à l'avant-dernier nœud (voir :doc:`../finishing`) ;
  ce nœud doit être à l'intérieur de l'entité, ou de l'autre côté de la limite.
* L'option d'évitement des intersections du projet est appliquée au résultat.
