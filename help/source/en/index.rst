Catmull-Digitize
=================

*Version française :* `documentation en français <../fr/index.html>`_

**Catmull-Digitize** is a QGIS plugin to draw shapes mixing curves and straight
lines with a single tool, without switching between digitizing tools.

Curves are computed with a **centripetal Catmull-Rom spline**: the curve goes
exactly through every clicked point, and the ends of a closed shape can be
smoothed together.

.. figure:: ../_static/img/hero_features_en.png
   :alt: Catmull-Digitize features
   :width: 100%

   What the tool does: shapes mixing curves and right angles, smooth closing,
   snapping and tracing, points along a curve, and the same input to add or fill a
   ring, reshape and split features.

With the plugin you can:

* digitize lines and polygons mixing smooth and cusp nodes;
* add or fill rings, reshape and split features with the same curves;
* create points at a regular spacing along a curve;
* use the QGIS snapping and tracing while drawing;
* customize the keyboard shortcuts, the drawing style and the curve settings.

Where to start?
---------------

* First use: :doc:`installation` then :doc:`quickstart`.
* To master the drawing: :doc:`drawing` and :doc:`finishing`.
* For a given operation: the page of the method (*Methods* menu).
* All the keys on a single page: :doc:`shortcuts`.
* Understanding the curve algorithm: :doc:`algorithm`.
* Vectorising archaeological records: :doc:`archaeology`.

.. toctree::
   :caption: Getting started
   :hidden:

   installation
   quickstart
   interface

.. toctree::
   :caption: Drawing
   :hidden:

   drawing
   finishing
   snapping
   behaviour

.. toctree::
   :caption: Methods
   :hidden:

   methods/digitize
   methods/rings
   methods/reshape
   methods/split
   methods/points

.. toctree::
   :caption: Further reading
   :hidden:

   algorithm
   archaeology

.. toctree::
   :caption: Configuration
   :hidden:

   settings
   shortcuts

.. toctree::
   :caption: Help
   :hidden:

   faq
   changelog
