Keyboard shortcuts
==================

Default shortcuts
-----------------

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Key
     - Action
   * - :kbd:`D`
     - :doc:`methods/digitize` method
   * - :kbd:`H`
     - :doc:`Add a ring <methods/rings>` method
   * - :kbd:`F`
     - :doc:`Fill a ring <methods/rings>` method
   * - :kbd:`R`
     - :doc:`methods/reshape` method
   * - :kbd:`O`
     - :doc:`methods/split` method
   * - :kbd:`N`
     - :doc:`methods/points` method
   * - :kbd:`Ctrl` (held) + click
     - Cusp node
   * - :kbd:`Backspace`
     - Remove the last node (or cancel the smooth closing being adjusted)
   * - :kbd:`Esc`
     - Discard the shape being drawn
   * - :kbd:`V`
     - Show / hide the vertices of the drawing
   * - :kbd:`P`
     - Open the settings
   * - :kbd:`²`
     - Open the *Parameters* tab
   * - :kbd:`Shift` + :kbd:`²`
     - Open the *Shortcuts* tab

Mouse actions (cannot be changed):

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Mouse
     - Action
   * - Left click
     - Place a node
   * - Right click
     - Finish the shape (see :doc:`finishing`)
   * - Double click on the first point
     - Smooth closing (snapping and self-snapping enabled)

QGIS shortcuts useful while drawing: :kbd:`S` toggles snapping, :kbd:`T` tracing,
:kbd:`Ctrl` + :kbd:`Z` undoes the last change of the layer.

Changing the shortcuts
----------------------

Open the settings, *Shortcuts* tab.

.. image:: ../_static/img/settings_shortcuts_en.png
   :alt: Shortcuts tab

Click in the field of an action and type the key combination. The clear button
(cross) removes the shortcut.

* The **Digitizing** group accepts a **single modifier key** (:kbd:`Ctrl`,
  :kbd:`Shift`, :kbd:`Alt`), useful for the cusp node held while clicking.
  The other groups do not.
* If the combination is already used by QGIS or by another action of the plugin,
  a window offers to **reassign** it.
* :kbd:`Ctrl+A`, :kbd:`Ctrl+C`, :kbd:`Ctrl+V`, :kbd:`Ctrl+X`, :kbd:`Ctrl+Z` and
  :kbd:`Ctrl+Y` are reserved; :kbd:`Meta` and :kbd:`AltGr` are refused.
* :guilabel:`Cancel` puts the shortcuts back as they were when the window opened.

The plugin actions are also listed in :menuselection:`Settings --> Keyboard Shortcuts`
of QGIS (search "CatmullDigitize"): a change made there is shown in this tab.
