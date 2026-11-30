Diviser
=======

*Raccourci :* :kbd:`O` — *couche de lignes ou de polygones en édition contenant au moins une géométrie.*

Dessinez une ligne qui **traverse complètement** les entités à couper.

.. list-table::
   :widths: 50 50
   :class: pairs

   * - .. figure:: ../../_static/img/split_before.png
          :width: 100%

          Avant : la ligne de coupe traverse le polygone de part en part.
     - .. figure:: ../../_static/img/split_after.png
          :width: 100%

          Après : deux entités, la nouvelle en orange.

* La partie validée de la ligne (jusqu'à l'avant-dernier nœud) doit sortir de l'entité.
* Si des entités sont sélectionnées, seules celles-ci sont coupées.
* Une entité dont la géométrie est invalide n'est pas coupée : elle clignote
  et un message donne son identifiant.
* Avec l’**édition topologique** activée, les nouveaux sommets sont aussi
  ajoutés aux entités voisines.
