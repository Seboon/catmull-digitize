Archaeological drawing
======================

The plugin suits the vectorisation of **archaeological records** (plans, sections,
finds): stone outlines and stratigraphic unit boundaries mix
smooth curves and sharp corners, which the tool draws without switching tools.

Preparing the drawing
---------------------

* Work on a **georeferenced background** (scanned field drawing, orthophoto) in a
  **projected CRS in metres**, or in the local site grid.
* Enable **snapping** and **self-snapping**: required to close outlines smoothly
  (see :ref:`en-smooth-closing`).
* Enable the project **avoid intersections** option for adjoining polygons
  (stratigraphic units, structures in contact): each new polygon stops at the edge
  of the existing ones.

Setting the vertex density
--------------------------

Use the **regular density** (:doc:`settings`, *Maximum distance between vertices*):
the vertices are spaced the same way on every curve. A simple rule starts from the
publication scale:

   **distance between vertices = target fineness on paper × scale denominator**

With a fineness of 0.25 mm on paper (the width of a fine line):

.. list-table::
   :header-rows: 1
   :widths: 40 60

   * - Publication scale
     - Maximum distance between vertices
   * - 1:10
     - 0.0025 m (2.5 mm)
   * - 1:20
     - 0.005 m (5 mm)
   * - 1:50
     - 0.0125 m (12.5 mm)
   * - 1:100
     - 0.025 m (2.5 cm)

A smaller value makes geometries heavier without any visible gain in print.
These values are guidelines: adapt them to the accuracy of your record.

Drawing
-------

* Place **few points**, where the direction changes: the curve does the rest.
  Too many close points make the outline hesitant.
* Use **cusp nodes** (:kbd:`Ctrl` + click) for sharp edges (dressed stones,
  corners of structures, breaks of slope in a section).
* For a **shared boundary** between two units, use **tracing** along the polygon
  already drawn (see :doc:`snapping`): no gap and no overlap.
* Close stone outlines with a **double click on the first point**, then adjust the
  junction before validating.
* To correct an existing outline, use :doc:`methods/reshape`; to cut a unit,
  :doc:`methods/split`.

Regular points
--------------

On a point layer, :doc:`methods/points` creates points at a regular spacing along
a path: for instance levelling points along a section axis.
