First drawing
=============

This tutorial draws a first polygon in a few clicks.

#. Select a **polygon layer** in the Layers panel and **toggle editing** on.
   The tool button becomes active.
#. Click the tool button, or press :kbd:`D`.
#. **Left click** to place points: the curve goes through each of them.
   The **solid** part is validated, the **dotted** part still depends on your
   next click.

   .. image:: ../_static/img/polygon_progress.png
      :alt: Polygon being drawn
      :width: 480px

#. For a sharp corner, hold :kbd:`Ctrl` while clicking (cusp node).
#. Misplaced point? :kbd:`Backspace` removes it. :kbd:`Esc` discards the shape.
#. To finish, **right click**: the shape is closed with a straight line.
   For a closing without any corner, see :ref:`en-smooth-closing`.
#. Fill in the attributes if the form opens: the feature is created.

.. tip::

   On right click, the shape stops at the **penultimate** point: the last click
   only gives the direction of the end of the curve (see :doc:`finishing`).

The same works on a **line** layer. On a **point** layer, the tool creates points
along the curve (see :doc:`methods/points`).
