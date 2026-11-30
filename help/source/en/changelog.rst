Changelog
=========

1.1
---

* Reorganised "About" tab (version, contacts, copyright).
* Compatible with **QGIS 4** (Qt6), still compatible with QGIS 3.30 and later.
* Curve engine rewritten: reliable undo, live update of the tension and of the
  number of nodes, adjustable smooth closing.
* Geometries created in the layer CRS and type (single/multi, Z/M).
* Avoid intersections respected; reshape and split fixed.
* New method **Points along the curve** (point layers).
* **Regular density**: maximum distance between the vertices of the curves, instead
  of a fixed number per segment.
* Rings, reshape and split only available when the layer has geometries.
* The shape being drawn adapts to a layer change instead of being lost.
* The :kbd:`Esc`, :kbd:`Backspace` and :kbd:`V` shortcuts no longer interfere
  with the other QGIS tools.
* Single modifier shortcuts (:kbd:`Ctrl`, :kbd:`Shift`, :kbd:`Alt`) are saved.
* Settings dialog fitted to its content; tooltips on the tension and the number of
  nodes; point spacing only enabled on a point layer.
* Settings dialog and action names translated according to the QGIS language
  (French, otherwise English); bilingual documentation.
* Direct access shortcuts to the tabs work even when the tool is not selected.

1.0
---

* Initial release.
