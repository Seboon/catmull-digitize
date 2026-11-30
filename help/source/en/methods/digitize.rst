Digitize freely
===============

*Shortcut:* :kbd:`D` — *line or polygon layer in edit mode.*

Creates a new line or polygon feature. The attribute form opens according to
your QGIS digitizing options. Drawing is described in :doc:`../drawing` and
closing in :doc:`../finishing`.

.. list-table::
   :widths: 50 50
   :class: pairs

   * - .. figure:: ../../_static/img/closing_2_closed.png
          :width: 100%

          Before: the drawn shape (here with a smooth closing).
     - .. figure:: ../../_static/img/closing_4_done.png
          :width: 100%

          After: the new feature.

On a polygon layer, the project avoid intersections option is applied to the new feature.
