Rings
=====

*Polygon layer in edit mode with at least one geometry.*

In the pictures, existing features are **blue**, created features **orange**,
and the drawing in progress **red**.

Add a ring
----------

*Shortcut:* :kbd:`H`

Draw a closed shape inside a polygon: it is **removed** from it and makes a hole.
If the shape overflows, the polygon edge is cut. A feature entirely covered is
deleted, and a message tells it.

.. list-table::
   :widths: 50 50
   :class: pairs

   * - .. figure:: ../../_static/img/ring_add_before.png
          :width: 100%

          Before: the ring shape, closed with a double click.
     - .. figure:: ../../_static/img/ring_add_after.png
          :width: 100%

          After: the polygon has a hole.

If features are selected, only they are modified.

Fill a ring
-----------

*Shortcut:* :kbd:`F`

Draw a closed shape covering a hole: a **new feature** fills it (with its
attribute form), and the other polygons overlapping it are cut so that nothing
overlaps. No need to follow the edge of the hole exactly: just cover it.

.. list-table::
   :widths: 50 50
   :class: pairs

   * - .. figure:: ../../_static/img/ring_fill_before.png
          :width: 100%

          Before: the shape covers the hole and overlaps the polygon.
     - .. figure:: ../../_static/img/ring_fill_after.png
          :width: 100%

          After: a new feature (orange) fills the area, the polygon is cut.
