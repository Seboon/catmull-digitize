Good to know
============

Changing layer while drawing
----------------------------

The shape being drawn is not lost when you change the current layer:

* **polygon ↔ line**: it is redrawn with the type of the new layer;
* **point layer**: the method switches to :doc:`methods/points`;
* **non-editable layer**: the shape stays displayed; go back to an editable
  layer to finish it.

The shape is discarded only when you **stop editing** the current layer.

Using other tools while drawing
-------------------------------

You can switch to another tool for a while (pan, zoom): the shape is kept as long
as a layer is being edited. The arrow keys pan the map without interrupting the drawing.

The drawing shortcuts (:kbd:`Backspace`, :kbd:`Esc`, :kbd:`V`) are only active
when the map has the focus: they do not interfere with the other QGIS tools.

When a shape is validated
-------------------------

* The geometry is **reprojected to the layer CRS** if it differs from the project CRS.
* It is converted to the **layer geometry type** (single or multi, with Z/M if
  needed, using the QGIS default Z and M values).
* The creation goes through the **QGIS tools**: attribute form, default values
  and *Reuse last entered attribute values* are respected
  (:menuselection:`Options --> Digitizing`).
* The project **avoid intersections** option is applied to polygons
  (digitize, fill ring, reshape).
