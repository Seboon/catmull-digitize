The interface
=============

Toolbar
-------

After the installation, a **CatmullDigitize** toolbar appears. If you cannot see
it, right-click on a toolbar area to show it.

.. image:: ../_static/img/toolbar.png
   :alt: Plugin toolbar

From left to right:

* the **tool button**, with a menu to choose the method;
* :guilabel:`Show/hide vertices` of the shape being drawn (:kbd:`V`);
* the plugin :guilabel:`Settings` (:kbd:`P`), see :doc:`settings`.

The help opens from :menuselection:`Help --> Plugins --> Catmull-Digitize` and
from the :guilabel:`About` tab of the settings.

Choosing a method
-----------------

Click the arrow of the tool button to choose the method, or use its shortcut.
The button keeps the last chosen method.

.. image:: ../_static/img/menu_en.png
   :alt: Methods menu

A method is only available if it makes sense for the current layer:

.. list-table::
   :header-rows: 1
   :widths: 30 12 58

   * - Method
     - Shortcut
     - Available when…
   * - :doc:`methods/digitize`
     - :kbd:`D`
     - line or polygon layer in edit mode
   * - :doc:`Add a ring <methods/rings>`
     - :kbd:`H`
     - polygon layer in edit mode with at least one geometry
   * - :doc:`Fill a ring <methods/rings>`
     - :kbd:`F`
     - polygon layer in edit mode with at least one geometry
   * - :doc:`methods/reshape`
     - :kbd:`R`
     - line or polygon layer in edit mode with at least one geometry
   * - :doc:`methods/split`
     - :kbd:`O`
     - line or polygon layer in edit mode with at least one geometry
   * - :doc:`methods/points`
     - :kbd:`N`
     - point layer in edit mode

If the chosen method becomes unavailable (layer change, all features deleted),
the tool switches to an available method.

.. note::

   For *Add a ring*, *Reshape* and *Split*: if features are **selected**, only
   they are modified. Otherwise, all the features touched by the drawing are.
