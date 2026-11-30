# Catmull-Digitize

QGIS plugin to digitize lines and polygons mixing **smooth curves and straight lines with a
single tool**. Curves are computed with a centripetal Catmull-Rom spline that goes exactly
through every clicked point; hold <kbd>Ctrl</kbd> while clicking to place a cusp node
(sharp corner).

![Features](help/source/_static/img/hero_features_en.png)

## Features

- curved and straight segments in the same shape, with a live preview while drawing
- smooth closing of polygons (requires snapping and self-snapping)
- snapping and tracing support, "avoid intersections" respected
- add ring, fill ring, reshape and split features with the same curves
- points at a regular spacing along a curve (point layers)
- regular vertex density (maximum distance between vertices), adjustable tension
- customizable keyboard shortcuts, line style and colours
- French and English interface and user guide

Compatible with **QGIS 3.30+ and QGIS 4** (Qt5 and Qt6). No external dependency.

## Installation

From QGIS: *Plugins ‣ Manage and Install Plugins…*, search for **Catmull-Digitize**.

## Documentation

User guide in French and English: <https://seboon.github.io/catmull-digitize/>
(sources in `help/source`, Sphinx). It is also included in the plugin package and opens
from the *About* tab of the settings dialog.

## Building the plugin package

```bash
pip install -r help/requirements.txt   # Sphinx, for the documentation
python make_release.py                 # -> dist/catmull_digitize_<version>.zip
```

`python make_release.py --doc-only` builds the documentation only (`help/build/html`).
The documentation is published on GitHub Pages by `.github/workflows/docs.yml`.

## License

Copyright (C) 2026 Sébastien Poudroux / Kheper 3D.
Released under the GNU General Public License v2 or later, see [LICENSE](LICENSE).
