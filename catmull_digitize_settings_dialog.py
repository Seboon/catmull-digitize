# -*- coding: utf-8 -*-
# ---------------------------------------------------------------------------
# Catmull-Digitize - QGIS plugin
# Settings dialog (parameters, shortcuts, about).
#
# Copyright (C) 2026 Sébastien Poudroux / Kheper 3D
# Contact: sebastien.poudroux@kheper3d.com
#
# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation; either version 2 of the License, or
# (at your option) any later version.
# ---------------------------------------------------------------------------
import configparser
import os

from qgis.PyQt import uic, sip
from qgis.PyQt import QtWidgets
from qgis.PyQt.QtWidgets import (QDialogButtonBox, QAction, QLineEdit, QMessageBox, QKeySequenceEdit,
                                 QToolTip, QLabel, QHBoxLayout, QVBoxLayout, QGroupBox, QWidget,
                                 QSizePolicy, QLayout)
from qgis.PyQt.QtCore import pyqtSignal, Qt, QCoreApplication, QEvent, QSignalBlocker, QSize
from qgis.PyQt.QtGui import QKeySequence, QIcon, QPixmap, QColor, QFontMetrics, QImage, QPainter
from qgis.PyQt.QtSvg import QSvgRenderer
from qgis.core import Qgis, QgsUnitTypes
from qgis.gui import QgsGui, QgsColorDialog, QgsCollapsibleGroupBox, QgsColorButton, QgsDoubleSpinBox

from .settings import SETTINGS, loadValues, saveSettings
from . import shortcut_utils as sc
from .doc import doc_url

# This loads your .ui file so that PyQt can populate your plugin with the elements from Qt Designer
FORM_CLASS, _ = uic.loadUiType(os.path.join(
    os.path.dirname(__file__), 'catmull_digitize_settings_dialog_base.ui'))

ICONS = os.path.join(os.path.dirname(__file__), "icons", "")
QWIDGETSIZE_MAX = 16777215
POINTS_ALONG_CURVE = "Points along the curve"
# Group box whose shortcuts may be a single modifier (Ctrl, Shift, Alt)
TOOL_GROUP_BOX = 'ShorcutsGroupBox'


class CatmullDigitizeSettingsDialog(QtWidgets.QDialog, FORM_CLASS):

    # Signals emitted while the values are edited (live preview)
    lineColorChange = pyqtSignal(QColor, name='lineColorChange')
    fillColorChange = pyqtSignal(QColor, name='fillColorChange')
    lineWidthChange = pyqtSignal(int, name='lineWidthChange')
    nodesChange = pyqtSignal(int, name='nodesChange')
    tighnessChange = pyqtSignal(float, name='tightnessChange')
    spacingChange = pyqtSignal(float, name='spacingChange')
    vertexSpacingChange = pyqtSignal(float, name='vertexSpacingChange')

    def __init__(self, actions=None, parent=None):
        """Constructor.

        :param actions: dict {accessible name of the QKeySequenceEdit: QAction}
        """
        super(CatmullDigitizeSettingsDialog, self).__init__(parent)
        from qgis.utils import iface
        self.iface = iface
        self.actions = dict(actions or {})
        self.blocker = None
        self.shiftPressed = False
        self.sequence = QKeySequence()
        self.pendingSequence = False
        self.previousText = ""
        self.initial_values = {}
        self.colorBeforeDialog = None
        self.dialog = None
        self.setupUi(self)
        self.setModal(True)
        self.addPointsAlongCurveWidgets()
        self.sequencesEdit = self.shortcuts_page.findChildren(QKeySequenceEdit)
        self.stackedWidget.currentChanged.connect(self.fitToPage)
        self.groupBoxes = self.findChildren(QgsCollapsibleGroupBox)
        for groupBox in self.groupBoxes:
            groupBox.collapsedStateChanged.connect(self.fitToPage)
        for child in self.sequencesEdit:
            child.installEventFilter(self)
            lineEdit = child.findChild(QLineEdit)
            lineEdit.setAlignment(Qt.AlignmentFlag.AlignCenter)
            # use the QGIS clear icon, connected once
            lineEdit.setClearButtonEnabled(True)
            actionClear = lineEdit.findChild(QAction)
            if actionClear is not None:
                actionClear.setIcon(QIcon(ICONS + "clearText_icon.svg"))
                actionClear.triggered.connect(lambda checked=False, target=child: self.resetState(target))
            lineEdit.setClearButtonEnabled(False)
        self.setShortcuts()

        for row, icon in ((0, "parameters_icon.svg"), (1, "shortcut_icon.png"), (2, "info.png")):
            self.menu_widget.item(row).setIcon(QIcon(QPixmap(ICONS + icon)))
        self.menu_widget.currentRowChanged.connect(self.stackedWidget.setCurrentIndex)
        self.menu_widget.setCurrentRow(0)
        for label, icon in (
                (self.TightnessLabel_Icon, "tension_icon.svg"),
                (self.NodeLabel_Icon, "nodes_icon.svg"),
                (self.LineWidthLabel_Icon, "lineWidth_icon.svg"),
                (self.LineColorLabel_Icon, "lineColor_icon.svg"),
                (self.FillColorLabel_Icon, "fillColor_icon.svg"),
                (self.CuspNodeLabel_Icon, "cuspnode_icon.svg"),
                (self.SmoothNodeLabel_Icon, "smoothNode_icon.svg"),
                (self.CancelLastPointLabel_Icon, "undo_icon.svg"),
                (self.ResetOperationLabel_Icon, "cancel_icon.svg"),
                (self.ShowHideVerticesLabelLabel_Icon, "showVerticesOn_icon.svg"),
                (self.LaunchToolLabel_Icon, "plugin_icon.svg"),
                (self.AddRingLabel_Icon, "addRing_icon.svg"),
                (self.FillRingLabel_Icon, "fillRing_icon.svg"),
                (self.ReshapeLabel_Icon, "reshape_icon.svg"),
                (self.ShortcutsLabel_Icon, "shortcut_icon_small.png"),
                (self.ParametersLabel_Icon, "parameters_icon.svg"),
                (self.DialogLabel_Icon, "settings_icon.svg"),
                (self.SplitLabel_Icon, "splitFeatures_icon.svg")):
            label.setPixmap(QPixmap(ICONS + icon))
        self.setLogo()
        self.relaxSizes()
        self.setDocumentationLink()
        self.buildAuthorBox()

        # Load settings
        self.loadValues()

        # Connect signals
        self.LineColorButton.colorChanged.connect(self.lineColorChange.emit)
        self.FillColorButton.colorChanged.connect(self.fillColorChange.emit)
        self.NodeSpinBox.valueChanged.connect(self.nodesChange.emit)
        self.NodeSpinBox.valueChanged.connect(self.on_nodeSpinbox_value_changed)
        self.LineWidthSpinBox.valueChanged.connect(self.lineWidthChange.emit)
        self.TightnessSpinBox.valueChanged.connect(self.tighnessChange.emit)
        self.TightnessSpinBox.valueChanged.connect(self.on_tightnessSpinbox_value_changed)
        self.SpacingSpinBox.valueChanged.connect(self.spacingChange.emit)
        self.VertexSpacingSpinBox.valueChanged.connect(self.vertexSpacingChange.emit)
        self.VertexSpacingSpinBox.valueChanged.connect(self.updateNodesState)
        self.updateNodesState()
        self.setInterpolationToolTips()
        if self.iface is not None:
            self.iface.mapCanvas().currentLayerChanged.connect(self.updatePointsSpacingState)
        self.updatePointsSpacingState()
        self.FillColorButton.colorClicked.connect(self.createFillcolorDialog)
        self.FillColorButton.menu().aboutToHide.connect(self.fillColorButtonMenuIsHidding)
        self.LineColorButton.colorClicked.connect(self.createLinecolorDialog)
        self.LineColorButton.menu().aboutToHide.connect(self.lineColorButtonMenuIsHidding)

        self.buttonBox.button(QDialogButtonBox.StandardButton.RestoreDefaults).clicked.connect(self.restoreSettings)
        self.buttonBox.button(QDialogButtonBox.StandardButton.Apply).clicked.connect(self.saveSettings)
        self.rejected.connect(self.resetSettings)
        self.accepted.connect(self.saveSettings)

    # ------------------------------------------------------------------ helpers
    def tr(self, message):
        return QCoreApplication.translate('CatmullDigitize', message)

    def actionFor(self, name):
        """QAction matching the accessible name of a QKeySequenceEdit."""
        action = self.actions.get(name)
        if action is not None and not sip.isdeleted(action):
            return action
        return QgsGui.shortcutsManager().actionByName(sc.ACTION_PREFIX + name)

    @staticmethod
    def lineEditOf(child):
        return child.findChild(QLineEdit)

    def isToolShortcut(self, child):
        """Shortcuts of the "Digitizing" group may be a single modifier."""
        parent = child.parentWidget()
        while parent is not None:
            if isinstance(parent, QgsCollapsibleGroupBox):
                return parent.accessibleName() == TOOL_GROUP_BOX or parent.objectName() == TOOL_GROUP_BOX
            parent = parent.parentWidget()
        return False

    def actionNameForSequence(self, sequence):
        """Accessible name of the shortcut matching `sequence` (native text), or None."""
        if not sequence:
            return None
        for child in self.sequencesEdit:
            if sip.isdeleted(child):
                continue
            lineEdit = self.lineEditOf(child)
            if lineEdit is not None and lineEdit.text() == sequence:
                return child.accessibleName()
        return None

    def openOnPage(self, row):
        self.menu_widget.setCurrentRow(row)
        self.fitToPage()
        if not self.isVisible():
            self.show()
        self.raise_()
        self.activateWindow()

    LOGO_WIDTH = 210  # logical pixels: wide enough for the line of text under the logo

    def setLogo(self):
        """About tab: Kheper3D logo, rendered from its SVG at the screen resolution."""
        renderer = QSvgRenderer(ICONS + "logoKheper3D.svg")
        if not renderer.isValid():
            self.logo.setText("Kheper3D")
            return
        default = renderer.defaultSize()
        size = QSize(self.LOGO_WIDTH, round(self.LOGO_WIDTH * default.height() / max(1, default.width())))
        ratio = self.devicePixelRatioF()
        image = QImage(size * ratio, QImage.Format.Format_ARGB32_Premultiplied)
        image.fill(Qt.GlobalColor.transparent)
        painter = QPainter(image)
        renderer.render(painter)
        painter.end()
        pixmap = QPixmap.fromImage(image)
        pixmap.setDevicePixelRatio(ratio)
        self.logo.setScaledContents(False)
        self.logo.setPixmap(pixmap)
        self.logo.setMinimumSize(0, 0)
        self.logo.setMaximumSize(QWIDGETSIZE_MAX, QWIDGETSIZE_MAX)
        self.logo.setFixedSize(size)

    @staticmethod
    def pluginMetadata():
        """Values of metadata.txt ([general] section)."""
        parser = configparser.ConfigParser(interpolation=None)
        try:
            parser.read(os.path.join(os.path.dirname(__file__), "metadata.txt"), encoding="utf-8")
            return dict(parser["general"])
        except (configparser.Error, KeyError, OSError):
            return {}

    def buildAuthorBox(self):
        """About tab, author box: logo on the left; plugin, author, contacts and copyright on the right."""
        box = self.AuthorGroupBox
        kept = (self.logo, self.WebsiteLink, self.AuthorLabel)
        for widget in kept:         # take them out of the old layout first, or they are deleted with it
            widget.setParent(None)
        old = box.layout()
        if old is not None:
            QWidget().setLayout(old)   # detach (and delete) the layout of the .ui
        for widget in kept:
            widget.setParent(box)
        meta = self.pluginMetadata()
        email = meta.get("email", "sebastien.poudroux@kheper3d.com")

        title = QLabel("<b>Catmull-Digitize</b>&nbsp;&nbsp;" + self.tr("version {}").format(meta.get("version", "")), box)
        font = title.font(); font.setPointSizeF(font.pointSizeF() * 1.25); title.setFont(font)
        description = QLabel(self.tr("Digitize shapes mixing curves and straight lines with a single tool."), box)
        description.setWordWrap(True)
        author = QLabel("<b>Sébastien Poudroux</b><br>Kheper 3D", box)
        self.WebsiteLink.setParent(box)
        self.WebsiteLink.setText('<a href="https://kheper3d.com">kheper3d.com</a>')
        self.WebsiteLink.setOpenExternalLinks(True)
        mail = QLabel('<a href="mailto:{0}">{0}</a>'.format(email), box)
        mail.setOpenExternalLinks(True)
        copyright_label = QLabel("© 2026 Sébastien Poudroux / Kheper 3D<br>" +
                                 self.tr("Licence: GNU GPL v2 or later"), box)
        small = copyright_label.font(); small.setPointSizeF(small.pointSizeF() * 0.9); copyright_label.setFont(small)
        copyright_label.setStyleSheet("color: #6b6b6b;")
        self.AuthorLabel.hide()
        self.copyrightLabel = copyright_label

        texts = QVBoxLayout()
        texts.setSpacing(4)
        for widget in (title, description):
            texts.addWidget(widget)
        texts.addSpacing(8)
        for widget in (author, self.WebsiteLink, mail):
            texts.addWidget(widget)
        texts.addStretch(1)
        texts.addSpacing(10)
        texts.addWidget(copyright_label)
        for widget in (title, description, author, self.WebsiteLink, mail, copyright_label):
            widget.setMinimumSize(0, 0)
            widget.setMaximumSize(QWIDGETSIZE_MAX, QWIDGETSIZE_MAX)
            widget.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Preferred)
            widget.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
            widget.show()
        description.setMinimumWidth(260)
        layout = QHBoxLayout(box)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(18)
        layout.addWidget(self.logo, 0, Qt.AlignmentFlag.AlignVCenter)
        layout.addLayout(texts, 1)
        box.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Preferred)
        box.setMinimumSize(0, 0)
        box.setMaximumSize(QWIDGETSIZE_MAX, QWIDGETSIZE_MAX)

    def setDocumentationLink(self):
        """About tab: link to the documentation (local copy in the QGIS language, or online)."""
        for label in (self.HelpLabel, self.HelpWebLink):
            label.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        self.HelpLabel.setText(self.tr("The user guide of the plugin:"))
        url = doc_url()
        if url is None:
            self.HelpWebLink.setText(self.tr("Documentation not available"))
            return
        self.HelpWebLink.setText('<a href="{}">{}</a>'.format(url.toString(), self.tr("Open the documentation")))
        self.HelpWebLink.setToolTip(url.toString())
        self.HelpWebLink.setTextFormat(Qt.TextFormat.RichText)
        self.HelpWebLink.setOpenExternalLinks(True)

    # ------------------------------------------------------------------ layout
    def addPointsAlongCurveWidgets(self):
        """Rows added to the .ui: regular vertex density, points spacing and the points shortcut."""
        # regular density: maximum distance between the vertices of the curves
        row = QHBoxLayout()
        icon = QLabel(self.InterpolationGroupBox)
        icon.setObjectName("VertexSpacingLabel_Icon")
        icon.setFixedSize(self.NodeLabel_Icon.minimumSize())
        icon.setScaledContents(self.NodeLabel_Icon.hasScaledContents())
        icon.setPixmap(QPixmap(ICONS + "nodes_icon.svg"))
        label = QLabel(self.tr("Maximum distance between vertices (regular density)"), self.InterpolationGroupBox)
        label.setObjectName("VertexSpacingLabel")
        label.setFont(self.NodeLabel.font())
        self.VertexSpacingSpinBox = QgsDoubleSpinBox(self.InterpolationGroupBox)
        self.VertexSpacingSpinBox.setObjectName("VertexSpacingSpinBox")
        self.VertexSpacingSpinBox.setFont(self.TightnessSpinBox.font())
        self.VertexSpacingSpinBox.setDecimals(3)
        self.VertexSpacingSpinBox.setRange(0.0, 9999.999)
        self.VertexSpacingSpinBox.setSingleStep(0.01)
        self.VertexSpacingSpinBox.setValue(0.0)
        self.VertexSpacingSpinBox.setClearValue(0.0)
        self.VertexSpacingSpinBox.setSpecialValueText(self.tr("Off"))
        self.VertexSpacingSpinBox.setToolTip(self.tr(
            "When set, the vertices of the curves are regularly spaced, at most this distance apart "
            "(map units), whatever the length of the segments. \"Off\": the number of nodes between "
            "each pair of points is used."))
        row.addWidget(icon)
        row.addWidget(label)
        row.addStretch(1)
        row.addWidget(self.VertexSpacingSpinBox)
        self.InterpolationGroupBox.layout().addLayout(row)

        # spacing, in the interpolation group
        row = QHBoxLayout()
        icon = QLabel(self.InterpolationGroupBox)
        icon.setObjectName("SpacingLabel_Icon")
        icon.setFixedSize(self.NodeLabel_Icon.minimumSize())
        icon.setScaledContents(self.NodeLabel_Icon.hasScaledContents())
        icon.setPixmap(QPixmap(ICONS + "pointsAlongCurve_icon.svg"))
        label = QLabel(self.tr("Spacing of the points along the curve"), self.InterpolationGroupBox)
        label.setObjectName("SpacingLabel")
        self.SpacingLabel = label
        label.setFont(self.NodeLabel.font())
        self.SpacingSpinBox = QgsDoubleSpinBox(self.InterpolationGroupBox)
        self.SpacingSpinBox.setObjectName("SpacingSpinBox")
        self.SpacingSpinBox.setFont(self.TightnessSpinBox.font())
        self.SpacingSpinBox.setDecimals(2)
        self.SpacingSpinBox.setRange(0.01, 99999.99)
        self.SpacingSpinBox.setValue(10.0)
        self.SpacingSpinBox.setClearValue(10.0)
        self.SpacingSpinBox.setMinimumWidth(self.NodeSpinBox.minimumWidth())
        self.SpacingSpinBox.setToolTip(self.tr("Distance between the points created by the "
                                               "\"Points along the curve\" method, in map units"))
        row.addWidget(icon)
        row.addWidget(label)
        row.addStretch(1)
        row.addWidget(self.SpacingSpinBox)
        self.InterpolationGroupBox.layout().addLayout(row)

        # shortcut, in the tools group
        model = self.Split_keySequenceEdit
        row = QHBoxLayout()
        icon = QLabel(self.ToolsGroupBox)
        icon.setObjectName("PointsLabel_Icon")
        icon.setFixedSize(self.SplitLabel_Icon.minimumSize())
        icon.setScaledContents(self.SplitLabel_Icon.hasScaledContents())
        icon.setPixmap(QPixmap(ICONS + "pointsAlongCurve_icon.svg"))
        label = QLabel(self.tr("Points along the curve"), self.ToolsGroupBox)
        label.setObjectName("PointsLabel")
        label.setFont(self.SplitLabel.font())
        edit = QKeySequenceEdit(self.ToolsGroupBox)
        edit.setObjectName("Points_keySequenceEdit")
        edit.setAccessibleName(POINTS_ALONG_CURVE)
        edit.setFont(model.font())
        edit.setMinimumSize(model.minimumSize())
        edit.setMaximumSize(model.maximumSize())
        edit.setSizePolicy(model.sizePolicy())
        edit.setFocusPolicy(model.focusPolicy())
        modelEdit = model.findChild(QLineEdit)
        if modelEdit is not None:
            edit.findChild(QLineEdit).setPlaceholderText(modelEdit.placeholderText())
        row.addWidget(icon)
        row.addWidget(label)
        row.addStretch(1)
        row.addWidget(edit)
        self.ToolsGroupBox.layout().addLayout(row)

    def relaxSizes(self):
        """
        The .ui file fixes many sizes (dialog, pages, labels): texts are truncated and the dialog
        cannot follow its content. Free them and let the dialog take the size of the current page.
        """
        self.setMinimumSize(0, 0)
        self.setMaximumSize(QWIDGETSIZE_MAX, QWIDGETSIZE_MAX)
        for widget in [self.stackedWidget] + [self.stackedWidget.widget(i) for i in range(self.stackedWidget.count())]:
            if widget.layout() is not None:
                # a "minimum size" constraint would pin the page to its biggest size, even when hidden
                widget.layout().setSizeConstraint(QLayout.SizeConstraint.SetDefaultConstraint)
            widget.setMinimumSize(0, 0)
            widget.setMaximumSize(QWIDGETSIZE_MAX, QWIDGETSIZE_MAX)
        for widget in self.stackedWidget.findChildren(QWidget):
            if isinstance(widget, QLabel):
                pixmap = widget.pixmap()
                if pixmap is not None and not pixmap.isNull():
                    continue  # icons and logo keep their size
                widget.setMinimumSize(0, 0)
                widget.setMaximumSize(QWIDGETSIZE_MAX, QWIDGETSIZE_MAX)
                widget.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Preferred)
            elif isinstance(widget, QGroupBox):
                widget.setMinimumSize(0, 0)
                widget.setMaximumSize(QWIDGETSIZE_MAX, QWIDGETSIZE_MAX)
                widget.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Preferred)
                if widget.layout() is None:
                    # content placed at absolute positions (e.g. the "Author" box): put it in a layout
                    children = [c for c in widget.children() if isinstance(c, QWidget)]
                    layout = QVBoxLayout(widget)
                    for child in children:
                        child.setMinimumSize(0, 0)
                        child.setMaximumSize(QWIDGETSIZE_MAX, QWIDGETSIZE_MAX)
                        layout.addWidget(child)
            elif widget.objectName().startswith("layoutWidget"):
                widget.setMinimumSize(0, 0)
                widget.setMaximumSize(QWIDGETSIZE_MAX, QWIDGETSIZE_MAX)
        # numeric fields: wide enough to show their whole value, all aligned
        spinBoxes = [self.LineWidthSpinBox, self.TightnessSpinBox, self.NodeSpinBox, self.SpacingSpinBox,
                     self.VertexSpacingSpinBox]
        for spinBox in spinBoxes:
            spinBox.setMinimumWidth(0)
            spinBox.setMaximumWidth(QWIDGETSIZE_MAX)
        width = max(spinBox.sizeHint().width() for spinBox in spinBoxes)
        for spinBox in spinBoxes:
            spinBox.setFixedWidth(width)
        for button in (self.LineColorButton, self.FillColorButton):
            button.setMinimumWidth(0)
            button.setMaximumWidth(QWIDGETSIZE_MAX)
            button.setFixedWidth(width)
        # informative field "Double click left" (not editable): wide enough for its text
        hint = self.SmoothNode_shortcut.text() or self.SmoothNode_shortcut.placeholderText()
        metrics = QFontMetrics(self.SmoothNode_shortcut.font())
        self.SmoothNode_shortcut.setMinimumWidth(0)
        self.SmoothNode_shortcut.setMaximumWidth(QWIDGETSIZE_MAX)
        self.SmoothNode_shortcut.setFixedWidth(metrics.horizontalAdvance(hint) + 16)
        # left menu: wide enough for its longest entry
        self.menu_widget.setMinimumSize(0, 0)
        self.menu_widget.setMaximumSize(QWIDGETSIZE_MAX, QWIDGETSIZE_MAX)
        width = self.menu_widget.sizeHintForColumn(0) + 2 * self.menu_widget.frameWidth() + 12
        self.menu_widget.setFixedWidth(width)
        # buttons: the .ui fixes them to 420 x 20 px, too small for translated labels and the
        # taller buttons of Qt6 / some styles (Restore defaults, OK, Cancel, Apply were cut)
        self.buttonBox.setMinimumSize(0, 0)
        self.buttonBox.setMaximumSize(QWIDGETSIZE_MAX, QWIDGETSIZE_MAX)
        self.buttonBox.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Fixed)
        # the dialog always takes the size of its content
        self.layout().setSizeConstraint(QLayout.SizeConstraint.SetFixedSize)

    def fitToPage(self, *args):
        """Only the current page counts in the size of the stacked widget."""
        current = self.stackedWidget.currentWidget()
        for i in range(self.stackedWidget.count()):
            page = self.stackedWidget.widget(i)
            policy = QSizePolicy.Policy.Preferred if page is current else QSizePolicy.Policy.Ignored
            page.setSizePolicy(policy, policy)
            # the minimum size of a QStackedWidget is the one of its biggest page, even hidden
            if page is current:
                page.setMaximumSize(QWIDGETSIZE_MAX, QWIDGETSIZE_MAX)
            else:
                page.setMaximumSize(0, 0)
            page.updateGeometry()
        self.stackedWidget.layout().invalidate()
        self.stackedWidget.updateGeometry()
        self.layout().invalidate()
        self.layout().activate()

    # backward compatible name (was overriding QWidget.adjustSize)
    def adjustPageSize(self, *args):
        self.fitToPage()

    # ------------------------------------------------------------------ shortcuts
    def setShortcuts(self):
        """Display the current shortcuts (they may have been changed in the QGIS shortcuts manager)."""
        for child in self.sequencesEdit:
            action = self.actionFor(child.accessibleName())
            text = sc.current_text(action) if action is not None else ""
            self.setEditText(child, text)

    def setEditText(self, child, text):
        lineEdit = self.lineEditOf(child)
        sequence = QKeySequence(text) if text else QKeySequence()
        with QSignalBlocker(child):
            child.setKeySequence(sequence)
        # setKeySequence cannot display a lone modifier: write the text ourselves
        lineEdit.setText(text)
        self.updateLineEdit(child, lineEdit)

    def assignShortcut(self, child, text):
        action = self.actionFor(child.accessibleName())
        if action is not None:
            sc.assign(action, text)
        self.setEditText(child, text)

    def showEvent(self, event):
        self.updatePointsSpacingState()
        unit = QgsUnitTypes.toAbbreviatedString(self.iface.mapCanvas().mapUnits()) if self.iface else ""
        self.SpacingSpinBox.setSuffix(" " + unit if unit else "")
        self.VertexSpacingSpinBox.setSuffix(" " + unit if unit else "")
        self.setShortcuts()
        self.fitToPage()
        self.setFocus()
        self.snapshot()
        super(CatmullDigitizeSettingsDialog, self).showEvent(event)

    def snapshot(self):
        """Remember the current values so that Cancel can restore them."""
        self.initial_values = {}
        for _, widgetName, _, _ in SETTINGS:
            widget = getattr(self, widgetName)
            self.initial_values[widgetName] = widget.color() if isinstance(widget, QgsColorButton) else widget.value()
        for child in self.sequencesEdit:
            self.initial_values[child.accessibleName()] = self.lineEditOf(child).text()

    def resetSettings(self):
        """Dialog rejected: go back to the state it had when opened (or at the last Apply)."""
        if not self.initial_values:
            return
        for _, widgetName, _, _ in SETTINGS:
            widget = getattr(self, widgetName)
            if widgetName not in self.initial_values:
                continue
            if isinstance(widget, QgsColorButton):
                widget.setColor(self.initial_values[widgetName])
            else:
                widget.setValue(self.initial_values[widgetName])
        for child in self.sequencesEdit:
            name = child.accessibleName()
            if name in self.initial_values and self.lineEditOf(child).text() != self.initial_values[name]:
                self.assignShortcut(child, self.initial_values[name])

    def saveSettings(self):
        for _, widgetName, _, _ in SETTINGS:
            saveSettings(getattr(self, widgetName))
        self.snapshot()

    def restoreSettings(self):
        """Restore defaults (kept only if the dialog is accepted or applied)."""
        for _, widgetName, _, default in SETTINGS:
            widget = getattr(self, widgetName)
            if isinstance(widget, QgsColorButton):
                widget.setColor(default)
            else:
                widget.setValue(default)
        for child in self.sequencesEdit:
            action = self.actionFor(child.accessibleName())
            if action is not None:
                self.assignShortcut(child, sc.default_text(action))

    def loadValues(self):
        for _, widgetName, _, _ in SETTINGS:
            widget = getattr(self, widgetName)
            value = loadValues(widget)
            if isinstance(widget, QgsColorButton):
                widget.setColor(value)
            else:
                widget.setValue(value)

    def resetState(self, target):
        """Clear button of a QKeySequenceEdit."""
        self.sequence = QKeySequence()
        self.pendingSequence = False
        self.previousText = ""
        self.assignShortcut(target, "")

    def fitBoxtoText(self, target, line, text, buttonOn=False):
        fm = QFontMetrics(line.font())
        width = fm.horizontalAdvance(text) + 12
        if buttonOn:
            width = width + 26
        target.setFixedSize(width, 20)

    # ------------------------------------------------------------------ colors
    def fillColorButtonMenuIsHidding(self):
        # We block the native QgsColorDialog exec() and open a new QgsColorDialog with show() instead.
        # Thus we keep signals and slots (live preview)
        selectColorAction = self.FillColorButton.menu().actions()[-1]
        if self.FillColorButton.menu().activeAction() == selectColorAction:
            self.blocker = QSignalBlocker(selectColorAction)
            self.createFillcolorDialog()

    def lineColorButtonMenuIsHidding(self):
        selectColorAction = self.LineColorButton.menu().actions()[-1]
        if self.LineColorButton.menu().activeAction() == selectColorAction:
            self.blocker = QSignalBlocker(selectColorAction)
            self.createLinecolorDialog()

    def _createColorDialog(self, button):
        self.colorBeforeDialog = QColor(button.color())
        self.dialog = QgsColorDialog(self)
        self.dialog.setColor(button.color())
        self.dialog.setTitle(self.tr("Select color..."))
        self.dialog.setWindowTitle(self.tr("Select color..."))
        self.dialog.setAllowOpacity(button.allowOpacity())
        self.dialog.setModal(True)
        self.dialog.currentColorChanged.connect(button.setColor)
        self.dialog.rejected.connect(lambda: button.setColor(self.colorBeforeDialog))
        self.dialog.finished.connect(self.restoreSignal)
        self.dialog.show()

    def createFillcolorDialog(self, *args):
        self._createColorDialog(self.FillColorButton)

    def createLinecolorDialog(self, *args):
        self._createColorDialog(self.LineColorButton)

    def restoreLineColor(self):
        if self.colorBeforeDialog is not None:
            self.LineColorButton.setColor(self.colorBeforeDialog)

    def restoreFillColor(self):
        if self.colorBeforeDialog is not None:
            self.FillColorButton.setColor(self.colorBeforeDialog)

    def restoreSignal(self, *args):
        if self.blocker:
            self.blocker.unblock()
            self.blocker = None

    # ------------------------------------------------------------------ key capture
    def translateModifiers(self, state, text):
        return sc.translate_modifiers(state, text)

    def eventFilter(self, obj, event):
        if obj not in self.sequencesEdit:
            return False
        lineEdit = obj.findChild(QLineEdit)
        etype = event.type()

        if etype == QEvent.Type.KeyPress:
            if event.isAutoRepeat():
                return True
            key = event.key()
            if key in (Qt.Key.Key_Meta, Qt.Key.Key_AltGr):
                self.iface.messageBar().pushMessage(self.tr("Info"),
                                                    self.tr("Sorry, this shortcut is not allowed by the plugin"),
                                                    level=Qgis.MessageLevel.Info, duration=3)
                lineEdit.setText(self.previousText)
                return True
            modifiers = event.modifiers()
            if key in sc.MODIFIER_KEYS or key in sc.NUMPAD_KEYS:
                if not self.shiftPressed:
                    self.sequence = sc.modifiers_sequence(key, modifiers)
                    lineEdit.setText(self.sequence.toString(QKeySequence.SequenceFormat.NativeText))
                    self.fitBoxtoText(obj, lineEdit, lineEdit.text(), True)
                    self.pendingSequence = True
                else:
                    self.shiftPressed = False
                return True
            self.sequence = QKeySequence(key | sc.translate_modifiers(modifiers, event.text()))
            lineEdit.setText(self.sequence.toString(QKeySequence.SequenceFormat.NativeText))
            self.fitBoxtoText(obj, lineEdit, lineEdit.text(), True)
            self.pendingSequence = True
            return True

        if etype == QEvent.Type.KeyRelease:
            if event.isAutoRepeat():
                return True
            if not self.pendingSequence:
                # the combination has already been handled when its first key was released
                return True
            self.pendingSequence = False
            text = self.sequence.toString(QKeySequence.SequenceFormat.NativeText)
            if sc.is_modifier_only(text) and not self.isToolShortcut(obj):
                lineEdit.setText(self.previousText)
                self.updateLineEdit(obj, lineEdit)
                self.iface.messageBar().pushMessage(
                    self.tr("Warning"),
                    self.tr("Sorry, this shortcut: {} is reserved for the Digitizing group shortcuts.").format(text),
                    level=Qgis.MessageLevel.Warning, duration=5)
                return True
            self.setLineEdit(obj, lineEdit, text, self.previousText)
            return True

        if etype == QEvent.Type.FocusOut:
            self.previousText = ""
            self.pendingSequence = False
            lineEdit.setClearButtonEnabled(False)
            self.updateLineEdit(obj, lineEdit)
            return False

        if etype == QEvent.Type.FocusIn:
            self.previousText = lineEdit.text()
            lineEdit.setClearButtonEnabled(True)
            actionClear = lineEdit.findChild(QAction)
            if actionClear is not None:
                actionClear.setIcon(QIcon(ICONS + "clearText_icon.svg"))
            text = lineEdit.text()
            if text:
                self.fitBoxtoText(obj, lineEdit, text, True)
            else:
                self.fitBoxtoText(obj, lineEdit, lineEdit.placeholderText(), False)
            return False

        return False

    def _confirmReassign(self, name):
        msgBox = QMessageBox(self)
        msgBox.setWindowTitle(self.tr("Catmull-Digitize"))
        msgBox.setText(self.tr("This shortcut is already assigned to action \"{}\". Reassign?").format(name))
        msgBox.setStandardButtons(QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        msgBox.setDefaultButton(QMessageBox.StandardButton.Yes)
        return msgBox.exec() == QMessageBox.StandardButton.Yes

    def updateShortcutSequence(self, obj, sequence, previousSequence=""):
        text = sequence.toString(QKeySequence.SequenceFormat.NativeText) if isinstance(sequence, QKeySequence) else str(sequence)
        if text in sc.GENERIC_SHORTCUTS:
            self.iface.messageBar().pushMessage(self.tr("Info"),
                                                self.tr("Sorry, this shortcut: {} is not allowed by the plugin").format(text),
                                                level=Qgis.MessageLevel.Info, duration=3)
            self.setEditText(obj, previousSequence)
            return
        if text == previousSequence:
            self.setEditText(obj, text)
            return

        own = self.actionFor(obj.accessibleName())
        # 1. conflict with another shortcut of the plugin (including the "modifier only" ones)
        for child in self.sequencesEdit:
            if child is not obj and self.lineEditOf(child).text() == text and text:
                other = self.actionFor(child.accessibleName())
                name = sc.display_name(other) if other is not None else child.accessibleName()
                if self._confirmReassign(name):
                    self.assignShortcut(child, "")
                    self.assignShortcut(obj, text)
                else:
                    self.setEditText(obj, previousSequence)
                obj.setFocus()
                return

        # 2. conflict with a shortcut of QGIS or of another plugin
        keySequence = QKeySequence(text)
        if text and not sc.is_modifier_only(text) and not keySequence.isEmpty():
            target = QgsGui.shortcutsManager().objectForSequence(keySequence)
            if target is not None and target is not own:
                if self._confirmReassign(sc.display_name(target)):
                    QgsGui.shortcutsManager().setKeySequence(target, "")
                    self.assignShortcut(obj, text)
                else:
                    self.setEditText(obj, previousSequence)
                obj.setFocus()
                return

        self.assignShortcut(obj, text)

    def setInterpolationToolTips(self):
        tension = self.tr(
            "Parametrization of the Catmull-Rom spline (α), from 0 to 1:\n"
            "0 = uniform: the curve may overshoot or loop when points are close;\n"
            "0.5 = centripetal (recommended): no loop, the curve follows the points closely;\n"
            "1 = chordal: rounder curves between distant points.")
        nodes = self.tr(
            "Number of intermediate vertices computed between two clicked points: each curved "
            "segment gets this number + 2 vertices, whatever its length.\n"
            "Higher = smoother curve but heavier geometry.\n"
            "Not used when a regular density (maximum distance between vertices) is set.")
        for widget in (self.TightnessSpinBox, self.TightnessLabel, self.TightnessLabel_Icon):
            widget.setToolTip(tension)
        for widget in (self.NodeSpinBox, self.NodeLabel, self.NodeLabel_Icon):
            widget.setToolTip(nodes)

    def cleanup(self):
        """Disconnect from QGIS before the plugin is unloaded."""
        if self.iface is not None:
            try:
                self.iface.mapCanvas().currentLayerChanged.disconnect(self.updatePointsSpacingState)
            except TypeError:
                pass

    def updatePointsSpacingState(self, *args):
        """The spacing of the points is only used by the method of the point layers."""
        layer = self.iface.mapCanvas().currentLayer() if self.iface is not None else None
        point_layer = (layer is not None and hasattr(layer, "geometryType")
                       and layer.geometryType() == Qgis.GeometryType.Point)
        for widget in (self.SpacingSpinBox, self.SpacingLabel):
            widget.setEnabled(point_layer)
        if point_layer:
            tip = self.tr("Distance between the points created by the \"Points along the curve\" "
                          "method, in map units")
        else:
            tip = self.tr("Only available when the active layer is a point layer "
                          "(\"Points along the curve\" method).")
        self.SpacingSpinBox.setToolTip(tip)
        self.SpacingLabel.setToolTip(tip)

    def updateNodesState(self, *args):
        """The number of nodes is not used when a regular density is set."""
        self.NodeSpinBox.setEnabled(self.VertexSpacingSpinBox.value() <= 0)

    def on_nodeSpinbox_value_changed(self, value):
        if value == self.NodeSpinBox.maximum():
            QToolTip.showText(self.NodeSpinBox.mapToGlobal(self.NodeSpinBox.rect().bottomRight()),
                              self.tr("Limit reached"))

    def on_tightnessSpinbox_value_changed(self, value):
        if value == self.TightnessSpinBox.maximum():
            QToolTip.showText(self.TightnessSpinBox.mapToGlobal(self.TightnessSpinBox.rect().bottomRight()),
                              self.tr("Limit reached"))

    def updateLineEdit(self, child, lineEdit):
        text = lineEdit.text()
        if text:
            self.fitBoxtoText(child, lineEdit, text, False)
        else:
            self.fitBoxtoText(child, lineEdit, lineEdit.placeholderText(), False)

    def setLineEdit(self, obj, lineEdit, text, previousText):
        lineEdit.setText(text)
        self.fitBoxtoText(obj, lineEdit, text, True)
        self.updateShortcutSequence(obj, text, previousText)
