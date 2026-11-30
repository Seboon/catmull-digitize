Points along the curve
======================

*Shortcut:* :kbd:`N` — *point layer in edit mode.*

Draw a curve: on right click, a point is created **every n metres** (map units)
along the validated part.

.. list-table::
   :widths: 50 50
   :class: pairs

   * - .. figure:: ../../_static/img/points_before.png
          :width: 100%

          Before: the future points (circles) are shown while drawing.
     - .. figure:: ../../_static/img/points_after.png
          :width: 100%

          After: the points are created at a regular spacing.

* The first and last points of the curve are always created; on a closed shape
  the start point is not duplicated.
* The spacing is set in :doc:`../settings` ("Spacing of the points along the
  curve") and applies live; this setting is only enabled when the active layer
  is a point layer.
* All the points are created in a single operation: one :kbd:`Ctrl` + :kbd:`Z`
  removes them all. The attribute form does not open; fields take their default values.

.. tip::

   This method suits **staking out** or setting out regular points along an
   axis. Use a projected CRS (metres): in a geographic CRS the spacing would be
   in degrees.
