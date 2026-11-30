Anneaux
=======

*Couche de polygones en édition contenant au moins une géométrie.*

Dans les illustrations, les entités existantes sont en **bleu**, les entités
créées en **orange**, le tracé en cours en **rouge**.

Ajouter un anneau
-----------------

*Raccourci :* :kbd:`H`

Dessinez une forme fermée à l'intérieur d'un polygone : elle en est **retirée**
et crée un trou. Si la forme déborde, le bord du polygone est entamé. Une entité
entièrement recouverte est supprimée, et un message l'indique.

.. list-table::
   :widths: 50 50
   :class: pairs

   * - .. figure:: ../../_static/img/ring_add_before.png
          :width: 100%

          Avant : la forme de l'anneau, fermée par un double-clic.
     - .. figure:: ../../_static/img/ring_add_after.png
          :width: 100%

          Après : le polygone est troué.

Si des entités sont sélectionnées, seules celles-ci sont modifiées.

Remplir un anneau
-----------------

*Raccourci :* :kbd:`F`

Dessinez une forme fermée qui recouvre un trou : une **nouvelle entité** la remplit
(avec son formulaire d'attributs), et les autres polygones qui la chevauchent
sont découpés pour éviter tout recouvrement. Inutile de suivre exactement le bord
du trou : il suffit de le recouvrir.

.. list-table::
   :widths: 50 50
   :class: pairs

   * - .. figure:: ../../_static/img/ring_fill_before.png
          :width: 100%

          Avant : la forme recouvre le trou en débordant sur le polygone.
     - .. figure:: ../../_static/img/ring_fill_after.png
          :width: 100%

          Après : une nouvelle entité (orange) occupe la zone, le polygone est découpé.
