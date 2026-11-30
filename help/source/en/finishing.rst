Finishing and closing a shape
=============================

Finishing: the right click
--------------------------

**Right click**: the shape is created from the solid part. It therefore stops at
the **penultimate** node, the last one only giving the direction of the end of
the curve.

.. list-table::
   :widths: 50 50
   :class: pairs

   * - .. figure:: ../_static/img/finish_before.png
          :width: 100%

          Before the right click: the last segment is dotted.
     - .. figure:: ../_static/img/finish_after.png
          :width: 100%

          After: the line stops at the penultimate node.

To end **exactly on the last point**, place it with :kbd:`Ctrl` (cusp node):
the segment leading to it is validated at once.

.. list-table::
   :widths: 50 50
   :class: pairs

   * - .. figure:: ../_static/img/finish_cusp_before.png
          :width: 100%

          Last point placed with :kbd:`Ctrl`: its segment is already solid.
     - .. figure:: ../_static/img/finish_cusp_after.png
          :width: 100%

          After the right click: the line goes up to that point.

Closing a polygon
-----------------

While a polygon is drawn, the validated part is closed by a straight line to the
first point, and the dotted preview shows the coming closing.

.. figure:: ../_static/img/polygon_progress.png
   :width: 60%

   Polygon being drawn.

Straight closing
~~~~~~~~~~~~~~~~

A **right click** closes the polygon with a **straight line** between the end of
the validated part and the first point: a corner appears at the junction.

.. figure:: ../_static/img/closing_straight.png
   :width: 60%

   Closing with a right click: cornered junction.

.. _en-smooth-closing:

Smooth closing
~~~~~~~~~~~~~~

For a shape without any corner, **double click on the first point**.

.. important::

   The double click must hit the first point **exactly**. Before drawing, enable
   in the **Snapping** toolbar:

   * **snapping** (at least to vertices);
   * **self-snapping**, which allows snapping to the shape being drawn.

   The cursor then snaps to the first point, shown by a magenta square
   (see :doc:`snapping`).

The curve closes smoothly, then the **start point follows the mouse** so that you
can adjust the junction:

.. list-table::
   :widths: 50 50
   :class: pairs

   * - .. figure:: ../_static/img/closing_1_before.png
          :width: 100%

          **1.** The cursor snaps to the first point (magenta square): double click.
     - .. figure:: ../_static/img/closing_2_closed.png
          :width: 100%

          **2.** The shape is closed without any corner.
   * - .. figure:: ../_static/img/closing_3_adjusted.png
          :width: 100%

          **3.** Move the mouse: the start point follows it and the junction adjusts.
     - .. figure:: ../_static/img/closing_4_done.png
          :width: 100%

          **4.** Right click: the shape is validated.

While adjusting:

* a **right click** validates the shape;
* a left click does nothing;
* :kbd:`Backspace` cancels the closing and goes back to the open drawing;
* :kbd:`Esc` discards the shape.

If the first node is a cusp node, the shape is closed on that point at once,
without adjustment. At least 3 nodes are needed to close a shape.

Smooth closing also works on a line layer (closed line).
