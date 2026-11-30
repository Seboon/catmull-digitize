FAQ
===

The tool button is greyed out.
   The current layer must be a vector layer **in edit mode**. For *Add/Fill a
   ring*, *Reshape* and *Split*, it must also contain at least one geometry
   (see :doc:`interface`).

My shape does not go up to my last click.
   This is intended: the last click gives the direction of the end of the
   curve. Finish with a cusp node (:kbd:`Ctrl` + click) so that the shape goes
   up to it (see :doc:`finishing`).

Double clicking on the first point does not close the shape.
   * Enable **snapping** and **self-snapping**: the double click must hit the
     first point exactly (magenta square).
   * At least 3 nodes are needed.
   * After the double click the shape is being **adjusted**: validate with a right
     click (see :doc:`finishing`).

"Clicking on the same previous point".
   A node cannot be placed on the previous one; move the mouse slightly.

Split or reshape does nothing.
   * Are features selected? Only they are processed then.
   * The split line must cross the feature completely; the reshape line must
     cut its boundary at least twice.
   * An invalid geometry must be fixed first
     (:menuselection:`Vector --> Geometry Tools --> Check Validity`).

Points along the curve are too close or too far apart.
   The spacing is in **map units**: in a project in degrees, a value of 10 means
   10 degrees. Use a projected CRS.

A green cross appears while drawing.
   It shows an invalid geometry (self-intersecting polygon…). Remove the last
   nodes with :kbd:`Backspace` and draw again.

I lost my shape when changing layer.
   It is discarded only when you **stop editing** the current layer. On a
   non-editable layer it stays displayed: go back to an editable layer to finish it.

My curves have too many vertices, or not enough.
   Set the **regular density** (*Maximum distance between vertices*) in the settings:
   the vertices are spaced the same way along the whole curve (see :doc:`algorithm`
   and, to choose the value, :doc:`archaeology`).
