Reshape geometry
================

*Shortcut:* :kbd:`R` — *line or polygon layer in edit mode with at least one geometry.*

Draw a line that **crosses the boundary** of the feature at least twice (or
starts and ends on a line): the part between the two intersections is replaced
by your drawing. On a polygon layer the drawing is made as a line.

.. list-table::
   :widths: 50 50
   :class: pairs

   * - .. figure:: ../../_static/img/reshape_before.png
          :width: 100%

          Before: the line leaves the polygon and comes back into it.
     - .. figure:: ../../_static/img/reshape_after.png
          :width: 100%

          After: the polygon follows the new boundary.

* If features are selected, only they are modified.
* Reminder: the line stops at the penultimate node (see :doc:`../finishing`);
  this node must be inside the feature, or on the other side of the boundary.
* The project avoid intersections option is applied to the result.
