Snapping and tracing
====================

The plugin uses the QGIS snapping and tracing. They are set in the **Snapping**
toolbar (:menuselection:`View --> Toolbars`) or in
:menuselection:`Project --> Snapping Options`.

Snapping
--------

With snapping enabled, a node clicked near a vertex or a segment of an existing
feature is placed exactly on it. The snapped point is shown by a magenta square.

.. list-table::
   :widths: 50 50
   :class: pairs

   * - .. figure:: ../_static/img/snapping_before.png
          :width: 100%

          The cursor snaps to a vertex of the existing curve (grey).
     - .. figure:: ../_static/img/snapping_after.png
          :width: 100%

          With this point placed with :kbd:`Ctrl`, the new line ends exactly on it.

Self-snapping
-------------

**Self-snapping** also allows snapping to the **shape being drawn**. It is required
for the :ref:`smooth closing <en-smooth-closing>`, which needs a double click
exactly on the first point.

Tracing
-------

With **tracing** enabled (:kbd:`T`) in addition to snapping, click on two snapped
points of an existing feature: the drawing follows the feature between them.
Before and after the traced part, the drawing stays free and curved.

.. list-table::
   :widths: 50 50
   :class: pairs

   * - .. figure:: ../_static/img/tracing_before.png
          :width: 100%

          Between two snapped points, the drawing follows the existing curve (grey).
     - .. figure:: ../_static/img/tracing_after.png
          :width: 100%

          The new line (black) takes exactly the part of the existing curve.

A traced part breaks the curve at both ends, like cusp nodes.
