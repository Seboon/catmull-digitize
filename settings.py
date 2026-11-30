# -*- coding: utf-8 -*-
# ---------------------------------------------------------------------------
# Catmull-Digitize - QGIS plugin
# Persistent settings of the plugin.
#
# Copyright (C) 2026 Sébastien Poudroux / Kheper 3D
# Contact: sebastien.poudroux@kheper3d.com
#
# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation; either version 2 of the License, or
# (at your option) any later version.
# ---------------------------------------------------------------------------
from qgis.PyQt.QtGui import QColor
from qgis.core import QgsSettings
from qgis.gui import QgsColorButton


SETTINGS = [
    ("CatmullDigitize/nodes", "NodeSpinBox", int, 10),
    ("CatmullDigitize/lineWidth", "LineWidthSpinBox", int, 1),
    ("CatmullDigitize/curveTension", "TightnessSpinBox", float, 0.5),
    ("CatmullDigitize/pointSpacing", "SpacingSpinBox", float, 10.0),
    ("CatmullDigitize/vertexSpacing", "VertexSpacingSpinBox", float, 0.0),
    ("CatmullDigitize/fillColor", "FillColorButton", QColor, QColor(255,0,0,30)),
    ("CatmullDigitize/lineColor", "LineColorButton", QColor, QColor(255,0,0,200))
]

def loadValues(widget):
    for key, widgetName, type_, default in SETTINGS:
        if widgetName == widget.objectName():
            return QgsSettings().value(key, default, type=type_)
        
def saveSettings(widget):
    for key, widgetName, _, _ in SETTINGS:
        if widgetName == widget.objectName():
            if isinstance(widget, QgsColorButton):
                QgsSettings().setValue(key, widget.color())
            else:
                QgsSettings().setValue(key, widget.value())

def restoreSettings(widget):
    for key, widgetName, _, default in SETTINGS:
        if widgetName == widget.objectName():
            QgsSettings().remove(key)
            if isinstance(widget, QgsColorButton):
                widget.setColor(default)
            else:
                widget.setValue(default)


