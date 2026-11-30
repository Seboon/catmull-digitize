Split features
==============

*Shortcut:* :kbd:`O` — *line or polygon layer in edit mode with at least one geometry.*

Draw a line that **completely crosses** the features to split.

.. list-table::
   :widths: 50 50
   :class: pairs

   * - .. figure:: ../../_static/img/split_before.png
          :width: 100%

          Before: the split line crosses the polygon from side to side.
     - .. figure:: ../../_static/img/split_after.png
          :width: 100%

          After: two features, the new one in orange.

* The validated part of the line (up to the penultimate node) must leave the feature.
* If features are selected, only they are split.
* A feature with an invalid geometry is not split: it flashes and a message
  gives its id.
* With **topological editing** enabled, the new vertices are also added to the
  neighbouring features.
