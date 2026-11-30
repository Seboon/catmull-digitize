Accrochage et traçage
=====================

Le plugin utilise l'accrochage et le traçage de QGIS. Ils se règlent dans la barre
d'outils **Accrochage** (:menuselection:`Vue --> Barres d'outils`) ou dans
:menuselection:`Projet --> Options d'accrochage`.

Accrochage
----------

Quand l'accrochage est actif, un nœud cliqué près d'un sommet ou d'un segment
d'une entité existante se place exactement dessus. Le point visé est signalé par
un carré magenta.

.. list-table::
   :widths: 50 50
   :class: pairs

   * - .. figure:: ../_static/img/snapping_before.png
          :width: 100%

          Le curseur s'accroche à un sommet de la courbe existante (en gris).
     - .. figure:: ../_static/img/snapping_after.png
          :width: 100%

          Ce point posé avec :kbd:`Ctrl`, la nouvelle ligne se termine exactement dessus.

Auto-accrochage
---------------

L’**auto-accrochage** permet de s'accrocher aussi à la **forme en cours de dessin**.
Il est indispensable pour la :ref:`fermeture lisse <fr-smooth-closing>`, qui demande
de double-cliquer exactement sur le premier point.

Traçage
-------

Avec le **traçage** activé (:kbd:`T`) en plus de l'accrochage, cliquez sur deux
points accrochés d'une entité existante : le tracé suit l'entité entre les deux.
Avant et après la portion tracée, le dessin reste libre et courbe.

.. list-table::
   :widths: 50 50
   :class: pairs

   * - .. figure:: ../_static/img/tracing_before.png
          :width: 100%

          Entre deux points accrochés, le tracé suit la courbe existante (en gris).
     - .. figure:: ../_static/img/tracing_after.png
          :width: 100%

          La nouvelle ligne (en noir) reprend exactement la portion de courbe existante.

Une portion tracée casse la courbe à ses deux extrémités, comme des nœuds anguleux.
