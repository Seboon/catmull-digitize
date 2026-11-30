# -*- coding: utf-8 -*-
# ---------------------------------------------------------------------------
# Catmull-Digitize - QGIS plugin
# Plugin entry point: makes the plugin known to QGIS.
#
# Copyright (C) 2026 Sébastien Poudroux / Kheper 3D
# Contact: sebastien.poudroux@kheper3d.com
#
# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation; either version 2 of the License, or
# (at your option) any later version.
# ---------------------------------------------------------------------------
"""This script initializes the plugin, making it known to QGIS."""


# noinspection PyPep8Naming
def classFactory(iface):  # pylint: disable=invalid-name
    """Load CatmullDigitize class from file CatmullDigitize.

    :param iface: A QGIS interface instance.
    :type iface: QgsInterface
    """
    #
    from .catmull_digitize import CatmullDigitize
    return CatmullDigitize(iface)
