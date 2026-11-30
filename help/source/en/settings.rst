Settings
========

Open the settings with the toolbar button or :kbd:`P`.
:kbd:`²` opens the *Parameters* tab directly, :kbd:`Shift` + :kbd:`²` the *Shortcuts* tab.

Style and curve changes are visible **live** on the shape being drawn.

Parameters tab
--------------

.. image:: ../_static/img/settings_parameters_en.png
   :alt: Parameters tab

.. list-table::
   :header-rows: 1
   :widths: 32 68

   * - Setting
     - Effect
   * - Line width
     - Width of the drawing and size of the vertices.
   * - Line color / Fill color
     - Colours of the drawing and of the polygon fill while drawing.
   * - Tension of the curve
     - Spline parametrization, from 0 to 1: 0 = uniform, **0.5 = centripetal**
       (default, no loops or cusps), 1 = chordal (more ample curve). See :doc:`algorithm`.
   * - Nodes between each pair of points
     - Number of intermediate vertices computed between two clicked points
       (0 to 50, 10 by default). The higher the value, the smoother the curve
       and the heavier the geometry. See :doc:`algorithm`.
   * - Maximum distance between vertices
     - **Regular density**: when a value is set, the vertices of the curves are
       regularly spread, never further apart than this distance (map units),
       whatever the length of the segments; the previous setting is then greyed out.
       *Off* (0, default): the number of nodes above is used. See :doc:`algorithm`.
   * - Spacing of the points along the curve
     - Distance between the points created by the :doc:`methods/points` method,
       in map units. **Only available when the active layer is a point layer**:
       the setting is greyed out otherwise.

Hover over a setting to show a tooltip summing up its effect.

Shortcuts tab
-------------

See :doc:`shortcuts`.

About tab
---------

.. image:: ../_static/img/settings_about_en.png
   :alt: About tab

Link to this documentation and author contact.

Buttons
-------

* :guilabel:`Apply` saves the values without closing the window.
* :guilabel:`OK` saves and closes.
* :guilabel:`Cancel` goes back to the state at opening (or at the last :guilabel:`Apply`),
  shortcuts included.
* :guilabel:`Restore Defaults` sets the original values back; they are only
  saved with :guilabel:`OK` or :guilabel:`Apply`.
