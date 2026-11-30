Terminer et fermer une forme
============================

Terminer : le clic droit
------------------------

**Clic droit** : la forme est créée avec la partie en trait plein. Elle s'arrête
donc à l’**avant-dernier** nœud, le dernier ne servant qu'à orienter la fin de la courbe.

.. list-table::
   :widths: 50 50
   :class: pairs

   * - .. figure:: ../_static/img/finish_before.png
          :width: 100%

          Avant le clic droit : le dernier segment est en pointillés.
     - .. figure:: ../_static/img/finish_after.png
          :width: 100%

          Après : la ligne s'arrête à l'avant-dernier nœud.

Pour terminer **exactement sur le dernier point**, posez-le avec :kbd:`Ctrl`
(nœud anguleux) : le segment qui y mène est validé tout de suite.

.. list-table::
   :widths: 50 50
   :class: pairs

   * - .. figure:: ../_static/img/finish_cusp_before.png
          :width: 100%

          Dernier point posé avec :kbd:`Ctrl` : son segment est déjà en trait plein.
     - .. figure:: ../_static/img/finish_cusp_after.png
          :width: 100%

          Après le clic droit : la ligne va jusqu'à ce point.

Fermer un polygone
------------------

Pendant le dessin d'un polygone, la partie validée est refermée par une droite
vers le premier point, et l'aperçu en pointillés montre la fermeture à venir.

.. figure:: ../_static/img/polygon_progress.png
   :width: 60%

   Polygone en cours de dessin.

Fermeture droite
~~~~~~~~~~~~~~~~

Un **clic droit** ferme le polygone par une **ligne droite** entre la fin de la
partie validée et le premier point : un angle apparaît à la jonction.

.. figure:: ../_static/img/closing_straight.png
   :width: 60%

   Fermeture par clic droit : jonction en angle.

.. _fr-smooth-closing:

Fermeture lisse
~~~~~~~~~~~~~~~

Pour une forme sans angle, **double-cliquez sur le premier point**.

.. important::

   Le double-clic doit tomber **exactement** sur le premier point. Avant de dessiner,
   activez dans la barre d'outils **Accrochage** :

   * l’**accrochage** (au moins sur les sommets) ;
   * l’**auto-accrochage**, qui permet de s'accrocher à la forme en cours de dessin.

   Le curseur s'accroche alors au premier point, signalé par un carré magenta
   (voir :doc:`snapping`).

La courbe se referme en continuité, puis le **point de départ suit la souris**
pour que vous ajustiez la jonction :

.. list-table::
   :widths: 50 50
   :class: pairs

   * - .. figure:: ../_static/img/closing_1_before.png
          :width: 100%

          **1.** Le curseur s'accroche au premier point (carré magenta) : double-cliquez.
     - .. figure:: ../_static/img/closing_2_closed.png
          :width: 100%

          **2.** La forme est refermée sans angle.
   * - .. figure:: ../_static/img/closing_3_adjusted.png
          :width: 100%

          **3.** Déplacez la souris : le point de départ la suit et la jonction s'ajuste.
     - .. figure:: ../_static/img/closing_4_done.png
          :width: 100%

          **4.** Clic droit : la forme est validée.

Pendant l'ajustement :

* le **clic droit** valide la forme ;
* le clic gauche est sans effet ;
* **Retour arrière** annule la fermeture et revient au tracé ouvert ;
* :kbd:`Échap` abandonne la forme.

Si le premier nœud est anguleux, la forme est fermée directement à ce point,
sans phase d'ajustement. Il faut au moins 3 nœuds pour fermer une forme.

La fermeture lisse fonctionne aussi sur une couche de lignes (ligne fermée).
