# -*- coding: utf-8 -*-
# ---------------------------------------------------------------------------
# Catmull-Digitize - QGIS plugin
# Plugin class and map tool (curves mixing smooth and cusp nodes).
#
# Copyright (C) 2026 Sébastien Poudroux / Kheper 3D
# Contact: sebastien.poudroux@kheper3d.com
#
# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation; either version 2 of the License, or
# (at your option) any later version.
# ---------------------------------------------------------------------------
import os.path

from qgis.PyQt import sip
from qgis.PyQt.QtCore import Qt, QCoreApplication, QTranslator
from qgis.PyQt.QtGui import QIcon, QDesktopServices, QCursor
from qgis.PyQt.QtWidgets import QAction, QActionGroup, QMenu, QToolButton, QWidgetAction
from qgis.core import (Qgis, QgsApplication, QgsCoordinateTransform, QgsCsException, QgsFeature, QgsVectorLayerUtils,
                       QgsFeatureRequest, QgsGeometry, QgsLineString, QgsMessageLog, QgsPoint,
                       QgsPointLocator, QgsPointXY, QgsProject, QgsSettings, QgsTracer,
                       QgsVectorLayer)
from qgis.gui import (QgsGui, QgsMapCanvasTracer, QgsMapToolCapture, QgsRubberBand,
                      QgsSnapIndicator, QgsVertexMarker)

from .catmull_digitize_settings_dialog import CatmullDigitizeSettingsDialog
from . import shortcut_utils as sc
from .doc import doc_url, qgis_language
from .spline import Node, segments, join, sample_along, catmullRomSpline  # noqa: F401 (catmullRomSpline kept for scripts)

# Set to True to get debug messages in the "CatmullDigitize" tab of the log panel
DEBUG = False

PLUGIN_NAME = "CatmullDigitize"
ICONS = os.path.join(os.path.dirname(__file__), "icons", "")

# Object names of the digitizing methods (also used as shortcut identifiers)
METHOD_DIGITIZE = "CatmullDigitize/digitize"
METHOD_ADD_RING = "CatmullDigitize/add ring"
METHOD_FILL_RING = "CatmullDigitize/fill ring"
METHOD_RESHAPE = "CatmullDigitize/reshape features"
METHOD_SPLIT = "CatmullDigitize/split features"
METHOD_POINTS = "CatmullDigitize/points along curve"
POLYGON_ONLY_METHODS = (METHOD_ADD_RING, METHOD_FILL_RING)
POINT_ONLY_METHODS = (METHOD_POINTS,)
# methods working on existing geometries: only available if the layer has some
EXISTING_GEOMETRY_METHODS = (METHOD_ADD_RING, METHOD_FILL_RING, METHOD_RESHAPE, METHOD_SPLIT)
LINE_CAPTURE_METHODS = (METHOD_RESHAPE, METHOD_SPLIT, METHOD_POINTS)

# Accessible names of the QKeySequenceEdit of the settings dialog for the tool helpers
CUSP_NODE = "Create a cusp node"
CANCEL_POINT = "Cancel last clicked point"
CANCEL_OPERATION = "Cancel current operation"
SHOW_HIDE_VERTICES = "Show-Hide vertices"
CAPTURE_ONLY = (CANCEL_POINT, CANCEL_OPERATION)


LEGACY_NAME = "FreeFormDigitize"   # name of the plugin before version 1.1
SETTINGS_NAME = "CatmullDigitize"


def migrate_legacy_settings(settings=None):
    """
    The plugin was called "Freeform Digitize": copy its settings (parameters, colours, custom
    shortcuts saved by the plugin or by the QGIS shortcuts manager) to the new name, once.
    Existing values under the new name are never overwritten.
    """
    settings = settings or QgsSettings()
    flag = SETTINGS_NAME + "/legacySettingsMigrated"
    if settings.value(flag, False, type=bool):
        return 0
    copied = 0
    for key in settings.allKeys():
        if LEGACY_NAME not in key:
            continue
        new_key = key.replace(LEGACY_NAME, SETTINGS_NAME)
        if not settings.contains(new_key):
            settings.setValue(new_key, settings.value(key))
            copied += 1
    settings.setValue(flag, True)
    return copied


def tr(message):
    return QCoreApplication.translate("CatmullDigitize", message)


def log(*args):
    if DEBUG:
        QgsMessageLog.logMessage(" ".join(str(a) for a in args), PLUGIN_NAME, Qgis.MessageLevel.Info)


def is_digitizable(layer):
    """Vector layer with lines or polygons."""
    return (isinstance(layer, QgsVectorLayer) and layer.isValid() and layer.isSpatial()
            and layer.geometryType() in (Qgis.GeometryType.Line, Qgis.GeometryType.Polygon))


def is_capture_layer(layer):
    """Vector layer the tool can work on: lines, polygons, or points (points along the curve)."""
    return (isinstance(layer, QgsVectorLayer) and layer.isValid() and layer.isSpatial()
            and layer.geometryType() in (Qgis.GeometryType.Point, Qgis.GeometryType.Line,
                                         Qgis.GeometryType.Polygon))


def is_layer_editable(layer):
    return is_capture_layer(layer) and layer.isEditable()


def method_allowed(method, layer, has_geometries):
    """Is a digitizing method usable on this (editable) layer?"""
    geometry_type = layer.geometryType()
    if method in POINT_ONLY_METHODS:
        return geometry_type == Qgis.GeometryType.Point
    if geometry_type not in (Qgis.GeometryType.Line, Qgis.GeometryType.Polygon):
        return False
    if method in POLYGON_ONLY_METHODS and geometry_type != Qgis.GeometryType.Polygon:
        return False
    if method in EXISTING_GEOMETRY_METHODS and not has_geometries:
        return False
    return True


def has_geometries(layer):
    """Does the layer (edit buffer included) contain at least one feature with a geometry?"""
    if layer.featureCount() == 0:
        return False
    request = QgsFeatureRequest().setNoAttributes().setLimit(1)
    request.setFilterExpression("$geometry IS NOT NULL")
    for _ in layer.getFeatures(request):
        return True
    return False


class CatmullDigitize:
    """QGIS Plugin Implementation."""

    # attribute, object name, accessible name (action text suffix), icon, default shortcut
    ACTIONS = (
        ("digitize_action", METHOD_DIGITIZE, "Digitize freely", "plugin_icon.svg", "D"),
        ("hole_action", METHOD_ADD_RING, "Add a ring", "addRing_icon.svg", "H"),
        ("fillHoleAction", METHOD_FILL_RING, "Fill a ring", "fillRing_icon.svg", "F"),
        ("reshape_action", METHOD_RESHAPE, "Reshape geometry", "reshape_icon.svg", "R"),
        ("split_action", METHOD_SPLIT, "Split features", "splitFeatures_icon.svg", "O"),
        ("points_action", METHOD_POINTS, "Points along the curve", "pointsAlongCurve_icon.svg", "N"),
        ("settings_action", "CatmullDigitize/open settings", "Settings...", "settings_icon.svg", "P"),
        ("cuspNodeShorcut", "CatmullDigitize/create a cusp node", CUSP_NODE, "cuspnode_icon.svg",
         sc.modifier_text(Qt.KeyboardModifier.ControlModifier)),
        ("cancelPoint", "CatmullDigitize/cancel last clicked point", CANCEL_POINT, "undo_icon.svg",
         sc.native(Qt.Key.Key_Backspace)),
        ("cancelOperation", "CatmullDigitize/cancel current operation", CANCEL_OPERATION,
         "cancel_icon.svg", sc.native(Qt.Key.Key_Escape)),
        ("showHideVertices", "CatmullDigitize/show-hide vertices", SHOW_HIDE_VERTICES,
         "showVerticesOn_icon.svg", sc.native(Qt.Key.Key_V)),
        ("accessParametersTab", "CatmullDigitize/direct access to the parameters tab", "Parameters Tab",
         "parameters_icon.svg", sc.native(Qt.Key.Key_twosuperior)),
        ("accessShortcutsTab", "CatmullDigitize/direct access to the shortcuts tab", "Shortcuts Tab",
         "shortcut_icon.png", sc.native(sc.enum_value(Qt.Modifier.SHIFT) | Qt.Key.Key_twosuperior)),
    )
    METHOD_ACTIONS = ("digitize_action", "hole_action", "fillHoleAction", "reshape_action", "split_action",
                      "points_action")
    # Shortcuts handled by the map tool: they must not steal the keys from the rest of QGIS
    TOOL_ACTIONS = ("cuspNodeShorcut", "cancelPoint", "cancelOperation", "showHideVertices")

    def __init__(self, iface):
        """Constructor.

        :param iface: An interface instance that will be passed to this class
            which provides the hook by which you can manipulate the QGIS
            application at run time.
        :type iface: QgsInterface
        """
        self.iface = iface
        migrate_legacy_settings()
        self.canvas = self.iface.mapCanvas()
        self.plugin_dir = os.path.dirname(__file__)
        self.translator = None
        locale = qgis_language() or "en"
        locale_path = os.path.join(self.plugin_dir, 'i18n', 'CatmullDigitize_{}.qm'.format(locale))
        if os.path.exists(locale_path):
            self.translator = QTranslator()
            if self.translator.load(locale_path):
                QCoreApplication.installTranslator(self.translator)
            else:
                self.translator = None

        self.editButton = self.iface.actionToggleEditing()
        self.mapTool = None
        self.formerTool = None
        self.customMapTool = None
        self.watchedLayer = None
        self.hasGeometriesCache = None
        self.allActions = []
        self.actionsByName = {}
        self.first_start = None

    # noinspection PyMethodMayBeStatic
    def tr(self, message):
        return tr(message)

    # ------------------------------------------------------------------ GUI
    def initGui(self):
        """Create the menu entries and toolbar icons inside the QGIS GUI."""
        main_window = self.iface.mainWindow()
        for attr, object_name, name, icon, shortcut in self.ACTIONS:
            action = QAction(QIcon(ICONS + icon), "Catmull-Digitize - {}".format(self.tr(name)), main_window)
            action.setObjectName(object_name)
            self.iface.registerMainWindowAction(action, shortcut)
            setattr(self, attr, action)
            self.allActions.append(action)
            self.actionsByName[name] = action

        for attr in self.TOOL_ACTIONS:
            getattr(self, attr).setShortcutContext(Qt.ShortcutContext.WidgetShortcut)
        # The tabs shortcuts must work everywhere, including from the settings dialog itself
        # A shortcut only works if its action belongs to a widget: attach them to the main window,
        # otherwise they were only caught by the map tool (i.e. when the plugin tool was active)
        for action in (self.accessParametersTab, self.accessShortcutsTab):
            action.setShortcutContext(Qt.ShortcutContext.ApplicationShortcut)
            main_window.addAction(action)

        self.helpAction = QAction(QIcon(ICONS + "plugin_icon.svg"), self.tr(u"Catmull-Digitize"), main_window)
        self.helpAction.setObjectName("catmullDigitizeHelp")
        self.helpAction.setWhatsThis(self.tr("Help"))
        self.helpAction.setStatusTip(self.tr("Help"))

        self.toolButton = QToolButton()
        self.toolButton.setObjectName("CatmullToolButton")
        self.toolButton.setPopupMode(QToolButton.ToolButtonPopupMode.MenuButtonPopup)
        self.toolButtonMenu = QMenu(self.toolButton)
        self.actions = [getattr(self, attr) for attr in self.METHOD_ACTIONS]
        self.actionGroup = QActionGroup(self.toolButtonMenu)
        for action in self.actions:
            action.setCheckable(True)
            action.setActionGroup(self.actionGroup)
            self.toolButtonMenu.addAction(action)
        self.toolButton.setMenu(self.toolButtonMenu)
        self.toolButton.setDefaultAction(self.digitize_action)
        self.toolButtonAction = QWidgetAction(main_window)
        self.toolButtonAction.setDefaultWidget(self.toolButton)

        self.toolbar = self.iface.addToolBar(self.tr("CatmullDigitize"))
        self.toolbar.setObjectName("catmullDigitize_toolbar")
        self.toolbar.addAction(self.toolButtonAction)
        self.toolbar.addAction(self.showHideVertices)
        self.toolbar.addAction(self.settings_action)
        self.iface.pluginHelpMenu().addAction(self.helpAction)

        self.settingsDialog = CatmullDigitizeSettingsDialog(self.actionsByName, main_window)
        self.customMapTool = CatmullDigitizeTool(self.iface, self.canvas, self.iface.cadDockWidget(),
                                                  self.settingsDialog, self.digitize_action,
                                                  self.cuspNodeShorcut)

        # Signals and slots (connected once)
        self.helpAction.triggered.connect(self.show_help)
        self.settings_action.triggered.connect(self.openParameters)
        self.accessParametersTab.triggered.connect(self.openParameters)
        self.accessShortcutsTab.triggered.connect(self.openShortcuts)
        self.toolButtonMenu.triggered.connect(self.setMethod)
        self.toolButton.clicked.connect(self.unsetDigitizeModeButton)
        self.showHideVertices.triggered.connect(self.setVerticesVisbility)
        self.cuspNodeShorcut.triggered.connect(self.cuspNode)
        self.cancelPoint.triggered.connect(self.undo)
        self.cancelOperation.triggered.connect(self.cancel)
        self.canvas.mapToolSet.connect(self.getMapTool)
        self.canvas.currentLayerChanged.connect(self.currentLayerChanged)
        self.editButton.toggled.connect(self.editMode)

        dlg = self.settingsDialog
        dlg.lineColorChange.connect(self.updateStyle)
        dlg.fillColorChange.connect(self.updateStyle)
        dlg.lineWidthChange.connect(self.updateStyle)
        dlg.nodesChange.connect(self.updateCurve)
        dlg.tighnessChange.connect(self.updateCurve)
        dlg.spacingChange.connect(self.updateCurve)
        dlg.vertexSpacingChange.connect(self.updateCurve)
        dlg.finished.connect(self.restoreLastTool)

        # The same in case of plugin reload
        self.currentLayerChanged(self.canvas.currentLayer())
        self.first_start = True

    def unsetDigitizeModeButton(self):
        """The native "digitize with segment / curve / stream" modes do not apply to this tool."""
        toolbar = self.iface.digitizeToolBar()
        button = toolbar.findChild(QToolButton, "mDigitizeModeToolButton") if toolbar else None
        if button is None and toolbar is not None:
            buttons = toolbar.findChildren(QToolButton)
            button = buttons[12] if len(buttons) > 12 else None
        if button is not None and button.isChecked():
            button.setChecked(False)
            button.setEnabled(False)

    # ------------------------------------------------------------------ slots
    def cuspNode(self):
        self.customMapTool.cuspNodeTriggered = True

    def undo(self):
        if self.mapTool is self.customMapTool and self.customMapTool.isCapturing():
            self.customMapTool.undo()

    def cancel(self):
        if self.mapTool is self.customMapTool and self.customMapTool.isCapturing():
            self.customMapTool.stopCapturing()

    def setVerticesVisbility(self):
        tool = self.customMapTool
        tool.setVerticesVisible(not tool.verticesVisible)
        icon = "showVerticesOn_icon.svg" if tool.verticesVisible else "showVerticesOff_icon.svg"
        self.showHideVertices.setIcon(QIcon(ICONS + icon))

    def getMapTool(self, currentTool, formerTool=None):
        self.mapTool = currentTool
        self.formerTool = formerTool
        ours = currentTool is self.customMapTool
        self.toolButton.setChecked(ours)
        if not ours:
            checked = self.actionGroup.checkedAction()
            if checked:
                checked.setChecked(False)

    def show_help(self):
        """Open the documentation (local copy in the QGIS language, or online)."""
        url = doc_url()
        if url is None:
            self.iface.messageBar().pushMessage(tr("Catmull-Digitize"),
                                                tr("The documentation is not available."),
                                                level=Qgis.MessageLevel.Warning, duration=5)
            return
        QDesktopServices.openUrl(url)

    def _layerSignals(self, layer):
        return ((layer.editingStarted, self.editingStarted),
                (layer.editingStopped, self.editingStopped),
                (layer.featureAdded, self.featureAdded),
                (layer.featuresDeleted, self.featuresDeleted))

    def _unwatchLayer(self):
        if self.watchedLayer is not None and not sip.isdeleted(self.watchedLayer):
            for signal, slot in self._layerSignals(self.watchedLayer):
                try:
                    signal.disconnect(slot)
                except TypeError:
                    pass
        self.watchedLayer = None
        self.hasGeometriesCache = None

    def currentLayerChanged(self, layer):
        self._unwatchLayer()
        if isinstance(layer, QgsVectorLayer):
            for signal, slot in self._layerSignals(layer):
                signal.connect(slot)
            self.watchedLayer = layer
        # switching layer keeps the shape being drawn (it adapts to the new layer)
        self.updateState(stopIfNotEditable=False)

    def editingStarted(self):
        self.hasGeometriesCache = None
        self.updateState()

    def editingStopped(self):
        self.hasGeometriesCache = None
        self.updateState(stopIfNotEditable=True)

    def featureAdded(self, fid=None):
        if self.hasGeometriesCache is not True:
            self.hasGeometriesCache = None
            self.updateState(stopIfNotEditable=False)

    def featuresDeleted(self, fids=None):
        self.hasGeometriesCache = None
        self.updateState(stopIfNotEditable=False)

    def layerHasGeometries(self, layer):
        if self.hasGeometriesCache is None or layer is not self.watchedLayer:
            value = has_geometries(layer)
            if layer is not self.watchedLayer:
                return value
            self.hasGeometriesCache = value
        return self.hasGeometriesCache

    def editMode(self, checked=None):
        # the toggle editing action also changes when the current layer changes: never stop here
        self.updateState(stopIfNotEditable=False)

    def updateState(self, stopIfNotEditable=True):
        """Enable the actions according to the current layer (vector, editable, geometry type)."""
        layer = self.canvas.currentLayer()
        editable = is_layer_editable(layer)
        with_geometries = editable and self.layerHasGeometries(layer)
        for action in self.actions:
            action.setEnabled(editable and method_allowed(action.objectName(), layer, with_geometries))
        enabled_methods = [a for a in self.actions if a.isEnabled()]
        self.toolButton.setEnabled(bool(enabled_methods))
        self.showHideVertices.setEnabled(editable)

        default = self.toolButton.defaultAction()
        if enabled_methods and default is not None and not default.isEnabled():
            # e.g. "Split" was selected and the layer has no geometry, or a point layer is selected
            replacement = enabled_methods[0]
            self.toolButton.setDefaultAction(replacement)
            self.customMapTool.setMethod(replacement)
            if self.mapTool is self.customMapTool:
                replacement.setChecked(True)

        if not editable and stopIfNotEditable and self.customMapTool is not None:
            self.customMapTool.stopCapturing()
            if self.canvas.mapTool() is self.customMapTool:
                pan = self.iface.actionPan()
                if pan is not None:
                    pan.trigger()
                if self.canvas.mapTool() is self.customMapTool:
                    self.canvas.unsetMapTool(self.customMapTool)

    def setMethod(self, action):
        if action is None or not action.isEnabled():
            return
        self.toolButton.setDefaultAction(action)
        self.customMapTool.setMethod(action)
        if self.canvas.mapTool() is not self.customMapTool:
            self.canvas.setMapTool(self.customMapTool)
        action.setChecked(True)
        self.toolButton.setChecked(True)

    def openParameters(self):
        self.openSettings(False)

    def openShortcuts(self):
        self.openSettings(True)

    def openSettings(self, isShortcutsActivated):
        self.settingsDialog.openOnPage(1 if isShortcutsActivated else 0)

    def updateStyle(self, *args):
        self.customMapTool.applyStyle()

    def updateCurve(self, *args):
        self.customMapTool.refreshPreview()

    def restoreLastTool(self, *args):
        self.updateState()
        if self.mapTool is self.customMapTool:
            default = self.toolButton.defaultAction()
            if default is not None:
                default.setChecked(True)

    # backward compatible names
    def updateLineColor(self, value):
        self.updateStyle()

    def updateFillColor(self, value):
        self.updateStyle()

    def updateLineWidth(self, value):
        self.updateStyle()

    def updateCurveTension(self, value):
        self.updateCurve()

    def updateNodes(self, value):
        self.updateCurve()

    def unload(self):
        """Removes the plugin menu item and icon from QGIS GUI."""
        tool = self.customMapTool
        if tool is not None:
            tool.stopCapturing()
            if self.canvas.mapTool() is tool:
                self.canvas.unsetMapTool(tool)
            tool.cleanup()

        for signal, slot in ((self.canvas.mapToolSet, self.getMapTool),
                             (self.canvas.currentLayerChanged, self.currentLayerChanged),
                             (self.editButton.toggled, self.editMode)):
            try:
                signal.disconnect(slot)
            except TypeError:
                pass
        self._unwatchLayer()

        for action in self.allActions:
            self.iface.unregisterMainWindowAction(action)
            QgsGui.shortcutsManager().unregisterAction(action)
        self.iface.pluginHelpMenu().removeAction(self.helpAction)
        for action in (self.accessParametersTab, self.accessShortcutsTab):
            self.iface.mainWindow().removeAction(action)

        self.iface.mainWindow().removeToolBar(self.toolbar)
        self.toolbar.deleteLater()
        self.settingsDialog.cleanup()
        self.settingsDialog.close()
        self.settingsDialog.deleteLater()
        if self.translator is not None:
            QCoreApplication.removeTranslator(self.translator)
        self.customMapTool = None


class CatmullDigitizeTool(QgsMapToolCapture):
    """Map tool drawing Catmull-Rom curves mixed with straight lines."""

    SAME_POINT_TOLERANCE_PX = 1.0
    CLOSE_TOLERANCE_PX = 6.0

    def __init__(self, iface, canvas, cadDockWidget, settingsDialog, toolButtonAction=None, cuspAction=None):
        super().__init__(canvas, cadDockWidget, QgsMapToolCapture.CaptureMode.CaptureNone)
        self.iface = iface
        self.canvas = canvas
        self.cadDockWidget = cadDockWidget
        self.settingsDialog = settingsDialog
        self.method = toolButtonAction
        self.cuspAction = cuspAction
        if toolButtonAction is not None:
            self.setAction(toolButtonAction)
        self.cursor = QgsApplication.getThemeCursor(QgsApplication.Cursor.CapturePoint)
        self.setCursor(self.cursor)

        self.nodes = []               # clicked points (map CRS)
        self.cursorPoint = None       # last known cursor position (map CRS)
        self.cursorTrace = None       # traced path from the last node to the cursor
        self.lastClickPixel = None
        self.mCapturing = False
        self.closing = False          # after a double click on the first node: adjust the closing
        self.closingOrigin = None     # position of the first node before the adjustment
        self.cuspNodeTriggered = False
        self.verticesVisible = True
        self.vertexPoints = []
        self.geometryError = []

        self.rubberBand = QgsRubberBand(canvas, Qgis.GeometryType.Line)
        self.tempRubberBand = QgsRubberBand(canvas, Qgis.GeometryType.Line)
        # preview of the points created by the "points along the curve" method
        self.pointsBand = QgsRubberBand(canvas, Qgis.GeometryType.Point)
        self.pointsBand.setIcon(QgsRubberBand.IconType.ICON_CIRCLE)
        self.snapIndicator = QgsSnapIndicator(canvas)
        self.snapper = self.canvas.snappingUtils()

        layerOptions = QgsVectorLayer.LayerOptions()
        layerOptions.skipCrsValidation = True
        layerOptions.loadDefaultStyle = False
        self.extraSnapLayer = QgsVectorLayer("LineString?crs=", "extra snap", "memory", layerOptions)
        self.extraSnapLayer.startEditing()
        f = QgsFeature()
        self.extraSnapLayer.addFeature(f)
        self.mExtraSnapFeatureId = f.id()

        canvas.currentLayerChanged.connect(self.currentLayerChanged)
        QgsProject.instance().snappingConfigChanged.connect(self.updateExtraSnapLayer)
        self.applyStyle()

    def cleanup(self):
        """Disconnect everything before the plugin is unloaded."""
        for signal, slot in ((self.canvas.currentLayerChanged, self.currentLayerChanged),
                             (QgsProject.instance().snappingConfigChanged, self.updateExtraSnapLayer)):
            try:
                signal.disconnect(slot)
            except TypeError:
                pass
        self.stopCapturing()
        try:
            self.snapper.removeExtraSnapLayer(self.extraSnapLayer)
        except RuntimeError:
            pass
        for item in (self.rubberBand, self.tempRubberBand, self.pointsBand):
            self._removeItem(item)
        self.snapIndicator.setMatch(QgsPointLocator.Match())

    # ------------------------------------------------------------ parameters
    def _dialogAlive(self):
        return self.settingsDialog is not None and not sip.isdeleted(self.settingsDialog)

    def tension(self):
        if self._dialogAlive():
            return float(self.settingsDialog.TightnessSpinBox.value())
        return float(QgsSettings().value("CatmullDigitize/curveTension", 0.5, type=float))

    def samples(self):
        """Points computed per curve segment: the intermediate nodes + both ends."""
        if self._dialogAlive():
            nodes = int(self.settingsDialog.NodeSpinBox.value())
        else:
            nodes = int(QgsSettings().value("CatmullDigitize/nodes", 10, type=int))
        return max(0, nodes) + 2

    def spacing(self):
        """Distance between the points of the "points along the curve" method (map units)."""
        if self._dialogAlive() and hasattr(self.settingsDialog, "SpacingSpinBox"):
            return float(self.settingsDialog.SpacingSpinBox.value())
        return float(QgsSettings().value("CatmullDigitize/pointSpacing", 10.0, type=float))

    def maxVertexSpacing(self):
        """Regular density: maximum distance between vertices (map units), None when off."""
        if self._dialogAlive() and hasattr(self.settingsDialog, "VertexSpacingSpinBox"):
            value = float(self.settingsDialog.VertexSpacingSpinBox.value())
        else:
            value = float(QgsSettings().value("CatmullDigitize/vertexSpacing", 0.0, type=float))
        return value if value > 0 else None

    def lineWidth(self):
        if self._dialogAlive():
            return int(self.settingsDialog.LineWidthSpinBox.value())
        return int(QgsSettings().value("CatmullDigitize/lineWidth", 1, type=int))

    def lineColor(self):
        if self._dialogAlive():
            return self.settingsDialog.LineColorButton.color()
        from qgis.PyQt.QtGui import QColor
        return QgsSettings().value("CatmullDigitize/lineColor", QColor(255, 0, 0, 200))

    def fillColor(self):
        if self._dialogAlive():
            return self.settingsDialog.FillColorButton.color()
        from qgis.PyQt.QtGui import QColor
        return QgsSettings().value("CatmullDigitize/fillColor", QColor(255, 0, 0, 30))

    def getToolButtonAction(self, new_value):
        self.setMethod(new_value)

    def setMethod(self, action):
        self.method = action
        if action is not None:
            self.setAction(action)
        self.refreshPreview()

    def methodName(self):
        return self.method.objectName() if self.method is not None else METHOD_DIGITIZE

    def layerGeometryType(self):
        layer = self.currentVectorLayer()
        return layer.geometryType() if layer is not None else Qgis.GeometryType.Unknown

    def isPolygonCapture(self):
        """Polygon layers are captured as polygons, except to reshape or split."""
        return (self.layerGeometryType() == Qgis.GeometryType.Polygon
                and self.methodName() not in LINE_CAPTURE_METHODS)

    # ------------------------------------------------------------ map tool
    def activate(self):
        self.snapper.addExtraSnapLayer(self.extraSnapLayer)
        QgsMapToolCapture.activate(self)
        self.setVerticesVisible(self.verticesVisible)
        self.rubberBand.show()
        self.tempRubberBand.show()

    def deactivate(self):
        # Keep the current capture if a layer is still being edited (e.g. switching to pan)
        layers = QgsProject.instance().mapLayers().values()
        if not any(is_layer_editable(layer) for layer in layers):
            self.stopCapturing()
        self.snapIndicator.setMatch(QgsPointLocator.Match())
        if not sip.isdeleted(self.extraSnapLayer):
            self.snapper.removeExtraSnapLayer(self.extraSnapLayer)
        QgsMapToolCapture.deactivate(self)

    def currentLayerChanged(self, layer):
        # The shape being drawn is kept: it is redrawn as a line or a polygon according to the new layer
        self.refreshPreview()

    def startCapturing(self):
        self.mCapturing = True

    def isCapturing(self):
        return self.mCapturing

    def size(self):
        return len(self.nodes)

    def cadCanvasPressEvent(self, event):
        pass

    def cadCanvasReleaseEvent(self, event):
        layer = self.currentVectorLayer()
        if layer is None:
            self.notifyNotVectorLayer()
            return
        if not layer.isEditable():
            self.notifyNotEditableLayer()
            return
        if not is_capture_layer(layer) or (layer.geometryType() == Qgis.GeometryType.Point
                                            and self.methodName() not in POINT_ONLY_METHODS):
            # the shape is kept: select a suitable layer or method to go on
            self._warn(tr("This method cannot be used on this layer."))
            return
        self.resetMarkersError()

        if event.button() == Qt.MouseButton.RightButton:
            self.finish()
            return
        if event.button() != Qt.MouseButton.LeftButton:
            return
        if self.closing:
            # the closing is being adjusted with the mouse: right click validates it
            return

        point = QgsPointXY(event.mapPoint())
        pixel = event.pixelPoint()

        if self.nodes:
            if self.lastClickPixel is not None and pixel == self.lastClickPixel:
                # second release of a double click
                if self._doubleClickOnFirstNode(pixel, event):
                    return
                self._warn(tr("Clicking on the same previous point"))
                return
            if self._isSamePoint(point, self.nodes[-1]):
                self._warn(tr("Clicking on the same previous snapped point"))
                return

        trace = None
        if self.nodes:
            trace = self._tracePath(QgsPointXY(self.nodes[-1].x, self.nodes[-1].y), point, event, True)
        self.nodes.append(Node(point.x(), point.y(), cusp=self._cuspActive(event), trace=trace))
        self.lastClickPixel = pixel
        self.cursorPoint = point
        self.cursorTrace = None
        self.startCapturing()
        self.refreshPreview()
        if len(self.nodes) > 2:
            self.createMarkersError()

    def cadCanvasMoveEvent(self, event):
        self.snapIndicator.setMatch(event.mapPointMatch())
        if not self.isCapturing() or not self.nodes:
            return
        point = QgsPointXY(event.mapPoint())
        if self.closing:
            # the start/end node of the closed shape follows the mouse
            self.nodes[0].x, self.nodes[0].y = point.x(), point.y()
            self.cursorPoint = point
            self.render()
            return
        last = self.nodes[-1]
        self.cursorTrace = self._tracePath(QgsPointXY(last.x, last.y), point, event, False)
        self.cursorPoint = point
        self.render()

    def _tracePath(self, start, end, event, addingVertex):
        """Path along the existing features between start and end, or None."""
        if not event.isSnapped() or not self.tracingEnabled():
            return None
        tracer = QgsMapCanvasTracer.tracerForCanvas(self.canvas)
        if not tracer:
            return None
        points, error = tracer.findShortestPath(start, end)
        if error != QgsTracer.PathError.ErrNone or len(points) < 2:
            tracer.reportError(error, addingVertex)
            return None
        tracer.reportError(QgsTracer.PathError.ErrNone, addingVertex)  # clear the message bar
        return [(p.x(), p.y()) for p in points]

    def tracingEnabled(self):
        tracer = QgsMapCanvasTracer.tracerForCanvas(self.canvas)
        return bool(tracer) and (not tracer.actionEnableTracing() or tracer.actionEnableTracing().isChecked()) \
            and (not tracer.actionEnableSnapping() or tracer.actionEnableSnapping().isChecked())

    def _cuspActive(self, event=None):
        """Is the "cusp node" shortcut held? A modifier shortcut is read from the event itself."""
        if self.cuspAction is not None:
            modifier = sc.modifier_of(sc.current_text(self.cuspAction))
            if modifier is not None and event is not None:
                return bool(event.modifiers() & modifier)
        return self.cuspNodeTriggered

    def _pixelOf(self, x, y):
        return self.toCanvasCoordinates(QgsPointXY(x, y))

    def _isSamePoint(self, point, node):
        if point == QgsPointXY(node.x, node.y):
            return True
        a = self._pixelOf(point.x(), point.y())
        b = self._pixelOf(node.x, node.y)
        return abs(a.x() - b.x()) < self.SAME_POINT_TOLERANCE_PX and abs(a.y() - b.y()) < self.SAME_POINT_TOLERANCE_PX

    def _doubleClickOnFirstNode(self, pixel, event):
        """
        Double click on the first node: close the shape.
        As in the original plugin, the click must be snapped exactly on the first node: snapping and
        self-snapping (snapping on the shape being drawn) must be enabled.
        If the first node is smooth, the closing is smoothed and its start/end node then follows the
        mouse so the junction can be adjusted; a right click validates. A cusp first node closes directly.
        """
        first = self._pixelOf(self.nodes[0].x, self.nodes[0].y)
        if len(self.nodes) < 3 or (first - pixel).manhattanLength() > self.CLOSE_TOLERANCE_PX * 2:
            return False
        last = self.nodes[-1]
        # the first release of the double click has normally added a node on the first point
        closing_node_added = (len(self.nodes) > 1 and
                              (self._pixelOf(last.x, last.y) - first).manhattanLength() <= self.CLOSE_TOLERANCE_PX * 2)
        snapped_on_first = (event.isSnapped()
                            and self._isSamePoint(QgsPointXY(event.mapPoint()), self.nodes[0]))
        if not snapped_on_first:
            # not a closing: remove the node added by the first click of the double click
            if closing_node_added:
                self.nodes.pop()
                self.refreshPreview()
            self._warn(tr("To close the shape, double click on its first point with snapping "
                          "and self-snapping enabled."), duration=5)
            return True
        if self.nodes[0].cusp:
            if closing_node_added:
                self.nodes[-1].cusp = True
            else:
                self.nodes.append(Node(self.nodes[0].x, self.nodes[0].y, cusp=True))
            self.finish()
            return True
        if closing_node_added:
            self.nodes.pop()
        if len(self.nodes) < 3:
            self._warn(tr("At least 3 nodes are needed to close the shape"))
            return True
        self.closing = True
        self.closingOrigin = (self.nodes[0].x, self.nodes[0].y)
        self.cursorPoint = None
        self.cursorTrace = None
        self.refreshPreview()
        self._info(tr("Move the mouse to adjust the closing, right click to validate."))
        return True

    # ------------------------------------------------------------ keyboard
    def keyPressEvent(self, event):
        if not self._dialogAlive():
            event.ignore()
            return
        sequence = sc.sequence_from_event(event)
        name = self.settingsDialog.actionNameForSequence(sequence) if sequence else None
        if name is None:
            event.ignore()
            return
        if name in CAPTURE_ONLY and not self.isCapturing():
            event.ignore()
            return
        if event.isAutoRepeat():
            self._markHandled(event)
            return
        action = self.settingsDialog.actionFor(name)
        if action is not None:
            action.trigger()
        self._markHandled(event)

    @staticmethod
    def _markHandled(event):
        # QGIS convention (see QgsMapToolCapture): a Backspace/Delete key managed by the map tool is
        # *ignored*, otherwise QGIS runs "Delete selected features" ("No feature selected" message)
        if event.key() in (Qt.Key.Key_Backspace, Qt.Key.Key_Delete):
            event.ignore()
        else:
            event.accept()

    def keyReleaseEvent(self, event):
        if not event.isAutoRepeat():
            self.cuspNodeTriggered = False
        event.ignore()

    # ------------------------------------------------------------ editing
    def undo(self, isAutoRepeat=False):
        """Remove the last clicked node (or leave the closing adjustment)."""
        if not self.nodes:
            return
        if self.closing:
            self.closing = False
            self.nodes[0].x, self.nodes[0].y = self.closingOrigin
            self.closingOrigin = None
            self.cursorPoint = None
            self.refreshPreview()
            return
        removed = self.nodes.pop()
        if not self.nodes:
            self.stopCapturing()
            return
        self.lastClickPixel = None
        self.cursorTrace = None
        self.cursorPoint = QgsPointXY(removed.x, removed.y)
        # put the cursor where the removed node was, so the preview does not jump
        position = self.toCanvasCoordinates(self.cursorPoint)
        QCursor.setPos(self.canvas.mapToGlobal(position))
        self.refreshPreview()
        self.resetMarkersError()
        self.createMarkersError()

    def stopCapturing(self):
        self.nodes = []
        self.cursorPoint = None
        self.cursorTrace = None
        self.lastClickPixel = None
        self.mCapturing = False
        self.closing = False
        self.closingOrigin = None
        self.cuspNodeTriggered = False
        self.rubberBand.reset(Qgis.GeometryType.Line)
        self.tempRubberBand.reset(Qgis.GeometryType.Line)
        self.pointsBand.reset(Qgis.GeometryType.Point)
        self.snapIndicator.setMatch(QgsPointLocator.Match())
        self.resetVertexPoint()
        self.resetMarkersError()
        self.updateExtraSnapLayer()

    def finish(self, closeSmooth=False):
        """
        Right click: build the geometry and apply the method.
        As in the original behaviour, the shape stops at the penultimate clicked node: the last
        click only gives the direction of the end of the curve (unless it is a cusp node).
        """
        points = self._solidPoints()
        closed = self.closing or self.isPolygonCapture()
        if len(set(points)) < (3 if closed else 2):
            self.stopCapturing()
            return
        geometry = self.currentGeometry()
        try:
            self.createFeature(geometry)
        finally:
            self.stopCapturing()

    # ------------------------------------------------------------ geometry
    def _segments(self, nodes, closed=False, light=False):
        """Curve segments; `light` ignores the regular density (fast checks on many vertices)."""
        max_spacing = None if light else self.maxVertexSpacing()
        return segments(nodes, self.tension(), self.samples(), closed, max_spacing)

    @staticmethod
    def _finalCount(nodes):
        """
        Number of segments that no longer depend on the next click (drawn in solid line):
        with Catmull-Rom the segment ending at the last node still depends on the next one,
        except when this last node breaks the curve (cusp or traced segment).
        """
        n = len(nodes)
        if n < 2:
            return 0
        last = nodes[-1]
        return n - 1 if (last.cusp or last.trace) else n - 2

    def _solidPoints(self, light=False):
        """Validated part of the shape (map coordinates)."""
        if self.closing:
            return join(self._segments(self.nodes, closed=True, light=light))
        return join(self._segments(self.nodes, light=light)[:self._finalCount(self.nodes)])

    def currentGeometry(self, closeSmooth=False, light=False):
        """Geometry of the validated part in map coordinates."""
        points = [QgsPointXY(x, y) for x, y in self._solidPoints(light)]
        if self.isPolygonCapture():
            if points and points[0] != points[-1]:
                points.append(points[0])
            return QgsGeometry.fromPolygonXY([points])
        if self.closing and points and points[0] != points[-1]:
            points.append(points[0])
        return QgsGeometry.fromPolylineXY(points)

    def refreshPreview(self):
        self.render()
        self.updateExtraSnapLayer()

    def render(self):
        """Update the rubber bands and the vertex markers from the nodes."""
        polygon = self.isPolygonCapture()
        geometry_type = Qgis.GeometryType.Polygon if polygon else Qgis.GeometryType.Line
        self.rubberBand.reset(geometry_type)
        self.tempRubberBand.reset(geometry_type)
        self.pointsBand.reset(Qgis.GeometryType.Point)
        self.applyStyle(render=False)
        n = len(self.nodes)
        if n and self.closing:
            # closed shape being adjusted: everything in the solid rubber band
            self._setPoints(self.rubberBand, self._solidPoints(), geometry_type)
        elif n:
            nodes = list(self.nodes)
            if self.cursorPoint is not None and not self._isSamePoint(self.cursorPoint, nodes[-1]):
                nodes.append(Node(self.cursorPoint.x(), self.cursorPoint.y(), trace=self.cursorTrace))
            segs = self._segments(nodes)
            # solid: segments fixed by the clicks (up to the penultimate node);
            # dotted: the last segment and the one following the cursor
            fixed = self._finalCount(self.nodes)
            solid = join(segs[:fixed]) or [self.nodes[0].xy()]
            temp = join(segs[fixed:])
            if polygon and temp:
                temp = temp + [self.nodes[0].xy()]
            self._setPoints(self.rubberBand, solid, geometry_type)
            self._setPoints(self.tempRubberBand, temp, geometry_type)
        if n and self.methodName() == METHOD_POINTS:
            self._setPoints(self.pointsBand, self._pointsAlong(), Qgis.GeometryType.Point)
        self._syncMarkers()

    def _pointsAlong(self):
        """Positions (map CRS) of the points created along the validated part of the curve."""
        return sample_along(self._solidPoints(), self.spacing(), closed=self.closing)

    @staticmethod
    def _setPoints(band, points, geometry_type=Qgis.GeometryType.Line):
        """Fill a rubber band in one go (fast, even with many vertices)."""
        if not points:
            return
        xy = [QgsPointXY(x, y) for x, y in points]
        if geometry_type == Qgis.GeometryType.Point:
            band.setToGeometry(QgsGeometry.fromMultiPointXY(xy))
        elif geometry_type == Qgis.GeometryType.Polygon and len(xy) >= 3:
            band.setToGeometry(QgsGeometry.fromPolygonXY([xy]))
        elif len(xy) >= 2:
            band.setToGeometry(QgsGeometry.fromPolylineXY(xy))
        else:
            band.addPoint(xy[0], True)

    def updateExtraSnapLayer(self, *args):
        """Allow snapping on the shape being drawn (self snapping)."""
        if self.extraSnapLayer is None or sip.isdeleted(self.extraSnapLayer):
            return
        geom = QgsGeometry()
        points = [QgsPointXY(x, y) for x, y in self._solidPoints()] if self.nodes else []
        if self.snapper.config().selfSnapping() and len(points) >= 2:
            self.extraSnapLayer.setCrs(self.canvas.mapSettings().destinationCrs())
            if (self.isPolygonCapture() or self.closing) and len(points) >= 3:
                points.append(points[0])
            geom = QgsGeometry.fromPolylineXY(points)
        self.extraSnapLayer.changeGeometry(self.mExtraSnapFeatureId, geom)

    # ------------------------------------------------------------ style & markers
    def applyStyle(self, render=True):
        width = self.lineWidth()
        line_color = self.lineColor()
        fill_color = self.fillColor()
        for band, style in ((self.rubberBand, Qt.PenStyle.SolidLine), (self.tempRubberBand, Qt.PenStyle.DotLine)):
            band.setWidth(width)
            band.setStrokeColor(line_color)
            band.setFillColor(fill_color)
            band.setLineStyle(style)
        self.pointsBand.setColor(line_color)
        self.pointsBand.setFillColor(fill_color)
        self.pointsBand.setWidth(max(1, width))
        self.pointsBand.setIconSize(6 + 2 * width)
        for marker in self.vertexPoints:
            self._styleMarker(marker)
        if render:
            self.canvas.refresh()

    def _styleMarker(self, marker):
        width = self.lineWidth()
        marker.setColor(self.lineColor())
        marker.setPenWidth(2 + width if width > 1 else 2)
        marker.setIconSize(4 + width if width > 1 else 4)

    def _syncMarkers(self):
        while len(self.vertexPoints) > len(self.nodes):
            self._removeItem(self.vertexPoints.pop())
        while len(self.vertexPoints) < len(self.nodes):
            marker = QgsVertexMarker(self.canvas)
            self._styleMarker(marker)
            self.vertexPoints.append(marker)
        for marker, node in zip(self.vertexPoints, self.nodes):
            marker.setIconType(QgsVertexMarker.IconType.ICON_BOX if node.cusp else QgsVertexMarker.IconType.ICON_CIRCLE)
            marker.setCenter(QgsPointXY(node.x, node.y))
            marker.setVisible(self.verticesVisible)

    def setVerticesVisible(self, visible):
        self.verticesVisible = bool(visible)
        for marker in self.vertexPoints:
            marker.setVisible(self.verticesVisible)

    def _removeItem(self, item):
        if item is not None and not sip.isdeleted(item) and item.scene() is not None:
            item.scene().removeItem(item)

    def resetVertexPoint(self):
        for marker in self.vertexPoints:
            self._removeItem(marker)
        self.vertexPoints = []

    def createMarkersError(self):
        if len(self.nodes) < 3:
            return
        # the validation is quadratic: check the shape with the default density, not the regular one
        geometry = self.currentGeometry(light=True)
        geometry.removeDuplicateNodes()
        if geometry.isNull() or geometry.isEmpty():
            return
        for error in geometry.validateGeometry(Qgis.GeometryValidationEngine.QgisInternal):
            if not error.hasWhere():
                continue
            marker = QgsVertexMarker(self.canvas)
            marker.setIconType(QgsVertexMarker.IconType.ICON_X)
            marker.setColor(Qt.GlobalColor.green)
            marker.setPenWidth(2)
            marker.setIconSize(8)
            marker.setCenter(error.where())
            self.geometryError.append(marker)

    def resetMarkersError(self):
        for marker in self.geometryError:
            self._removeItem(marker)
        self.geometryError = []

    # ------------------------------------------------------------ messages
    def _bar(self):
        return self.iface.messageBar()

    def _warn(self, text, title=None, duration=3):
        self._bar().pushMessage(title or tr("Catmull-Digitize"), text, level=Qgis.MessageLevel.Warning, duration=duration)

    def _info(self, text, duration=3):
        self._bar().pushMessage(tr("Catmull-Digitize"), text, level=Qgis.MessageLevel.Info, duration=duration)

    # ------------------------------------------------------------ feature creation
    def _defaultZ(self):
        return self.defaultZValue() if hasattr(self, "defaultZValue") else 0.0

    def _defaultM(self):
        return self.defaultMValue() if hasattr(self, "defaultMValue") else 0.0

    def _coerce(self, geometry, layer):
        """Convert to the layer geometry type (single/multi, Z, M)."""
        parts = geometry.coerceToType(layer.wkbType(), self._defaultZ(), self._defaultM())
        if not parts:
            return None
        if len(parts) > 1:
            # single part layer and several parts: keep the biggest one
            parts.sort(key=lambda g: g.area() if g.type() == Qgis.GeometryType.Polygon else g.length(),
                       reverse=True)
            self._warn(tr("The result has several parts, only the biggest one is kept "
                          "(the layer only accepts single geometries)."))
        return parts[0]

    def _avoidLayers(self, layer):
        project = QgsProject.instance()
        mode = project.avoidIntersectionsMode()
        if mode == Qgis.AvoidIntersectionsMode.AvoidIntersectionsCurrentLayer:
            return [layer]
        if mode == Qgis.AvoidIntersectionsMode.AvoidIntersectionsLayers:
            return list(project.avoidIntersectionsLayers())
        return []

    def _avoidBlockers(self, layer, bbox):
        """Fetch once (and transform to the layer CRS) the polygon features of the avoid-intersection layers
        intersecting bbox. Repeated provider queries per candidate feature made reshape very slow."""
        blockers = []
        if bbox is None or bbox.isNull() or bbox.isEmpty():
            return blockers
        project = QgsProject.instance()
        for other in self._avoidLayers(layer):
            if not isinstance(other, QgsVectorLayer) or not other.isValid():
                continue
            if other.geometryType() != Qgis.GeometryType.Polygon:
                continue
            to_other = QgsCoordinateTransform(layer.crs(), other.crs(), project)
            to_layer = QgsCoordinateTransform(other.crs(), layer.crs(), project)
            try:
                rect = to_other.transformBoundingBox(bbox)
            except QgsCsException:
                continue
            request = QgsFeatureRequest().setFilterRect(rect).setNoAttributes()
            for feature in other.getFeatures(request):
                g = QgsGeometry(feature.geometry())
                if g.isNull():
                    continue
                try:
                    g.transform(to_layer)
                except QgsCsException:
                    continue
                blockers.append((other, feature.id(), g, g.boundingBox()))
        return blockers

    def _avoidIntersections(self, geometry, layer, ignore_fid=None, blockers=None):
        """Remove from a polygon the parts overlapping the "avoid intersections" layers."""
        if geometry.type() != Qgis.GeometryType.Polygon:
            return geometry
        if blockers is None:
            blockers = self._avoidBlockers(layer, geometry.boundingBox())
        box = geometry.boundingBox()
        for other, fid, g, gbox in blockers:
            if other is layer and fid == ignore_fid:
                continue
            if not gbox.intersects(box):
                continue
            if g.intersects(geometry):
                geometry = geometry.difference(g)
                if geometry.isEmpty():
                    break
        return geometry

    def _candidates(self, layer, geometry):
        """Selected features if any, otherwise all the features touched by the geometry."""
        if layer.selectedFeatureCount():
            features = layer.selectedFeatures()
        else:
            features = layer.getFeatures(QgsFeatureRequest().setFilterRect(geometry.boundingBox()))
        return [f for f in features if f.hasGeometry() and f.geometry().intersects(geometry)]

    def createFeature(self, mapGeometry=None):
        layer = self.currentVectorLayer()
        if layer is None or not layer.isEditable():
            return False
        if mapGeometry is None:
            mapGeometry = self.currentGeometry()
        if self.methodName() == METHOD_POINTS:
            done = self._pointsAlongCurve(layer)
            layer.triggerRepaint()
            return done
        geometry = QgsGeometry(mapGeometry)
        transform = QgsCoordinateTransform(self.canvas.mapSettings().destinationCrs(), layer.crs(),
                                           QgsProject.instance())
        if not transform.isShortCircuited():
            try:
                geometry.transform(transform)
            except QgsCsException:
                self._warn(tr("Cannot transform the point to the layers coordinate system"))
                return False
        geometry.removeDuplicateNodes()
        if geometry.isNull() or geometry.isEmpty():
            return False

        method = self.methodName()
        log("createFeature", method, geometry.asWkt(2))
        if method == METHOD_ADD_RING:
            done = self._addRing(layer, geometry)
        elif method == METHOD_FILL_RING:
            done = self._fillRing(layer, geometry)
        elif method == METHOD_RESHAPE:
            done = self._reshape(layer, geometry)
        elif method == METHOD_SPLIT:
            done = self._split(layer, geometry)
        else:
            done = self._digitize(layer, geometry)
        layer.triggerRepaint()
        return done

    def _pointsAlongCurve(self, layer):
        """Create a point every `spacing` (map units) along the validated curve."""
        if layer.geometryType() != Qgis.GeometryType.Point:
            return False
        transform = QgsCoordinateTransform(self.canvas.mapSettings().destinationCrs(), layer.crs(),
                                           QgsProject.instance())
        context = layer.createExpressionContext()
        features = []
        for x, y in self._pointsAlong():
            geometry = QgsGeometry.fromPointXY(QgsPointXY(x, y))
            if not transform.isShortCircuited():
                try:
                    geometry.transform(transform)
                except QgsCsException:
                    self._warn(tr("Cannot transform the point to the layers coordinate system"))
                    return False
            geometry = self._coerce(geometry, layer)
            if geometry is not None:
                features.append(QgsVectorLayerUtils.createFeature(layer, geometry, {}, context))
        if not features:
            return False
        layer.beginEditCommand(tr("CatmullDigitize : Points along the curve"))
        if not layer.addFeatures(features):
            layer.destroyEditCommand()
            self._warn(tr("The points could not be added to the layer."))
            return False
        layer.endEditCommand()
        self._info(tr("{} point(s) created.").format(len(features)))
        return True

    def _addFeature(self, layer, geometry):
        geometry = self._coerce(geometry, layer)
        if geometry is None:
            return False, None
        ok, feature = self.iface.vectorLayerTools().addFeature(layer, {}, geometry)
        return ok, feature

    def _digitize(self, layer, geometry):
        geometry = self._avoidIntersections(geometry, layer, None, self._avoidBlockers(layer, geometry.boundingBox()))
        if geometry.isEmpty():
            self._warn(tr("The feature has been completely removed by the avoid intersections option."))
            return False
        ok, _ = self._addFeature(layer, geometry)
        if ok:
            self._nodeTopologicalPoints(layer)
        return ok

    def _nodeTopologicalPoints(self, layer):
        """Add the clicked nodes of the current capture (not the sampled spline vertices) as topological
        points, like the native digitizing tools. Dense spline vertices made this very slow."""
        try:
            raw = [QgsPointXY(n.x, n.y) for n in self.nodes]
            if not raw:
                return
            xform = QgsCoordinateTransform(self.canvas.mapSettings().destinationCrs(), layer.crs(),
                                           QgsProject.instance())
            if not xform.isShortCircuited():
                raw = [xform.transform(point) for point in raw]
            self._topologicalPoints(QgsGeometry.fromMultiPointXY(raw))
        except Exception:
            pass

    def _topologicalPoints(self, geometry):
        """Mirror the native topological editing: add the vertices of the new geometry to the
        shared edges of every editable spatial layer when topological editing is enabled."""
        try:
            if geometry is None or geometry.isEmpty() or not QgsProject.instance().topologicalEditing():
                return
            for other in QgsProject.instance().mapLayers().values():
                if not isinstance(other, QgsVectorLayer) or not other.isValid():
                    continue
                if not other.isSpatial() or not other.isEditable():
                    continue
                try:
                    other.addTopologicalPoints(geometry)
                except Exception:
                    pass
        except Exception:
            pass

    def _addRing(self, layer, ring):
        features = self._candidates(layer, ring)
        if not features:
            self._warn(tr("The ring does not intersect any feature."))
            return False
        layer.beginEditCommand(tr("CatmullDigitize : Hole added"))
        deleted = 0
        for feature in features:
            new_geometry = feature.geometry().difference(ring)
            if new_geometry.isEmpty():
                layer.deleteFeature(feature.id())
                deleted += 1
            else:
                new_geometry = self._coerce(new_geometry, layer)
                if new_geometry is not None:
                    layer.changeGeometry(feature.id(), new_geometry)
        layer.endEditCommand()
        self._nodeTopologicalPoints(layer)
        if deleted:
            self._info(tr("{} feature(s) entirely covered by the ring have been deleted.").format(deleted), 5)
        return True

    def _fillRing(self, layer, geometry):
        ok, new_feature = self._addFeature(layer, geometry)
        if not ok:
            return False
        cutter = new_feature.geometry() if new_feature is not None and new_feature.hasGeometry() else geometry
        self._nodeTopologicalPoints(layer)
        request = QgsFeatureRequest().setFilterRect(cutter.boundingBox())
        others = [f for f in layer.getFeatures(request)
                  if (new_feature is None or f.id() != new_feature.id())
                  and f.hasGeometry() and f.geometry().intersects(cutter)]
        if others:
            layer.beginEditCommand(tr("CatmullDigitize : Fill Hole added"))
            for feature in others:
                new_geometry = feature.geometry().difference(cutter)
                if new_geometry.isEmpty():
                    continue
                new_geometry = self._coerce(new_geometry, layer)
                if new_geometry is not None:
                    layer.changeGeometry(feature.id(), new_geometry)
            layer.endEditCommand()
        return True

    def _lineOf(self, geometry):
        if geometry.isMultipart():
            lines = geometry.asMultiPolyline()
            points = lines[0] if lines else []
        else:
            points = geometry.asPolyline()
        return [QgsPointXY(p) for p in points]

    def _noFeatureMessage(self, title, layer):
        if layer.selectedFeatureCount():
            text = tr("Features are selected: the operation only applies to them. "
                      "Unselect the features to apply it to all of them.")
        else:
            text = tr("The line does not intersect any feature.")
        self._bar().pushMessage(title, text, level=Qgis.MessageLevel.Warning, duration=5)


    def _editablePolygonLayers(self, layer):
        """The layer being reshaped plus every other editable polygon vector layer of the project."""
        layers = [layer]
        for other in QgsProject.instance().mapLayers().values():
            if (other is not layer and isinstance(other, QgsVectorLayer) and other.isValid()
                    and other.isEditable() and other.geometryType() == Qgis.GeometryType.Polygon):
                layers.append(other)
        return layers

    def _transferReshapedArea(self, layer, before, after):
        """Topological reshape: merge the area cut off by a reshape into the adjacent editable polygon
        that shares the most boundary with it (largest overlap area first, then shared boundary length,
        then the neighbour's own area). Features that reshapeGeometry touched but did not change are
        still valid neighbours; overlay/container polygons that merely cover the strip are ignored."""
        if layer.geometryType() != Qgis.GeometryType.Polygon or not before:
            return
        changed = []
        for fid, old in before.items():
            new = after.get(fid)
            if new is None:
                continue
            same = (old.area() == new.area() and old.equals(new))
            if not same:
                changed.append(fid)
        if not changed:
            return
        changed_set = set(changed)
        for fid in changed:
            old = before[fid]
            new = after[fid]
            lost = old.difference(new)
            gained = new.difference(old)
            if not lost.isEmpty() and lost.area() > 0:
                delta, mode = lost, 'give'
            elif not gained.isEmpty() and gained.area() > 0:
                delta, mode = gained, 'take'
            else:
                continue
            delta_box = delta.boundingBox()
            delta_area = delta.area()
            request = QgsFeatureRequest().setFilterRect(delta_box).setNoAttributes()
            best = None
            best_layer = None
            best_key = None
            for other in (layer,):
                for neighbour in other.getFeatures(request):
                    if other is layer and neighbour.id() in changed_set:
                        continue
                    if not neighbour.hasGeometry():
                        continue
                    g = neighbour.geometry()
                    if not g.boundingBox().intersects(delta_box):
                        continue
                    if mode == 'give' and not g.intersects(delta):
                        continue
                    inter = g.intersection(delta)
                    if inter is None or inter.isEmpty():
                        continue
                    if inter.area() >= delta_area * 0.999:
                        # a polygon that simply covers the strip (e.g. a map-sheet index layer) is not a neighbour
                        continue
                    if inter.area() > 0:
                        key = (inter.area(), inter.length(), g.area())
                    else:
                        key = (0.0, inter.length(), g.area())
                    if best_key is None or key > best_key:
                        best_key = key
                        best = neighbour
                        best_layer = other
            if best is None or best_key is None or (best_key[0] <= 0 and best_key[1] <= 0):
                continue
            nb = QgsGeometry(best.geometry())
            result = nb.combine(delta) if mode == 'give' else nb.difference(delta)
            if result.isEmpty():
                continue
            result = self._coerce(result, best_layer)
            if result is not None:
                best_layer.changeGeometry(best.id(), result)

    def _reshape(self, layer, line):
        points = self._lineOf(line)
        if len(points) < 2:
            return False
        reshape_line = QgsLineString([QgsPoint(p) for p in points])
        features = self._candidates(layer, line)
        if not features:
            self._noFeatureMessage(tr("No feature reshaped"), layer)
            return False
        layer.beginEditCommand(tr("CatmullDigitize : Reshape added"))
        reshaped = 0
        polygon_layer = layer.geometryType() == Qgis.GeometryType.Polygon
        # Avoid-intersection layers are queried once for the whole reshape (was once per candidate feature).
        blockers = None
        if polygon_layer and features:
            big = features[0].geometry().boundingBox()
            for other_feature in features[1:]:
                big.combineExtentWith(other_feature.geometry().boundingBox())
            blockers = self._avoidBlockers(layer, big)
        before = {}
        after = {}
        for feature in features:
            old_geometry = QgsGeometry(feature.geometry())
            geometry = QgsGeometry(old_geometry)
            if geometry.reshapeGeometry(reshape_line) != Qgis.GeometryOperationResult.Success:
                continue
            if polygon_layer:
                geometry = self._avoidIntersections(geometry, layer, feature.id(), blockers)
                if geometry.isEmpty():
                    continue
            geometry = self._coerce(geometry, layer)
            if geometry is not None and layer.changeGeometry(feature.id(), geometry):
                reshaped += 1
                before[feature.id()] = old_geometry
                after[feature.id()] = QgsGeometry(geometry)
        if reshaped:
            layer.endEditCommand()
            if QgsProject.instance().topologicalEditing():
                # topological reshape: hand the cut-off area to the touching neighbour and take back
                # any area that was taken from a neighbour, so shared boundaries stay gap-free
                try:
                    self._transferReshapedArea(layer, before, after)
                except Exception:
                    pass
                self._nodeTopologicalPoints(layer)
            return True
        layer.destroyEditCommand()
        self._bar().pushMessage(tr("No feature reshaped"),
                                tr("The reshape line must cross the feature boundary at least twice "
                                   "(or start/end on a line)."), level=Qgis.MessageLevel.Warning, duration=5)
        return False

    def _split(self, layer, line):
        points = self._lineOf(line)
        if len(points) < 2:
            return False
        features = self._candidates(layer, line)
        if not features:
            self._noFeatureMessage(tr("No feature split"), layer)
            return False
        invalid = [f for f in features if not f.geometry().isGeosValid()]
        if invalid:
            ids = ", ".join(str(f.id()) for f in invalid)
            self._bar().pushMessage(tr("No feature split"),
                                    tr("The geometry of the feature(s) {} is invalid. "
                                       "Please fix it before trying to split it.").format(ids),
                                    level=Qgis.MessageLevel.Warning, duration=8)
            self.canvas.flashGeometries([f.geometry() for f in invalid], layer.crs())
            return False

        layer.beginEditCommand(tr("CatmullDigitize : Split added"))
        topological = QgsProject.instance().topologicalEditing()
        curve = QgsLineString([QgsPoint(p) for p in points])
        try:
            result, topology_points = layer.splitFeatures(curve, False, topological)
        except (TypeError, ValueError):
            result, topology_points = layer.splitFeatures(points, topological), []
        if result == Qgis.GeometryOperationResult.Success and topological:
            # add the new vertices to the neighbouring features (as the native split tool does),
            # including features of the other editable spatial layers (cross-layer topology)
            others = [other for other in QgsProject.instance().mapLayers().values()
                      if other is not layer and isinstance(other, QgsVectorLayer) and other.isValid()
                      and other.isSpatial() and other.isEditable()]
            for point in topology_points:
                layer.addTopologicalPoints(point)
                for other in others:
                    try:
                        other.addTopologicalPoints(point)
                    except Exception:
                        pass
        if result == Qgis.GeometryOperationResult.Success:
            layer.endEditCommand()
            return True
        layer.destroyEditCommand()
        reasons = {
            Qgis.GeometryOperationResult.NothingHappened:
                tr("The line must cross the features completely."),
            Qgis.GeometryOperationResult.InvalidBaseGeometry:
                tr("A geometry is invalid. Please fix it before trying to split it."),
            Qgis.GeometryOperationResult.GeometryEngineError:
                tr("Geometry engine error."),
        }
        self._bar().pushMessage(tr("No feature split"), reasons.get(result, str(result)),
                                level=Qgis.MessageLevel.Warning, duration=5)
        return False
