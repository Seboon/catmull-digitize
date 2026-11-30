# -*- coding: utf-8 -*-
# ---------------------------------------------------------------------------
# Catmull-Digitize - QGIS plugin
# Keyboard shortcut helpers (Qt5 / Qt6).
#
# Copyright (C) 2026 Sébastien Poudroux / Kheper 3D
# Contact: sebastien.poudroux@kheper3d.com
#
# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation; either version 2 of the License, or
# (at your option) any later version.
# ---------------------------------------------------------------------------
"""
Shared helpers for the CatmullDigitize keyboard shortcuts.

QgsShortcutsManager cannot store a shortcut made of a single modifier
("Ctrl", "Shift", "Alt"): QKeySequence("Ctrl+") is empty. The plugin uses such
shortcuts for the digitizing helpers (e.g. hold Ctrl to create a cusp node), so
they are stored in our own QgsSettings key and read back from there.
"""

from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtGui import QKeySequence
from qgis.core import QgsSettings
from qgis.gui import QgsGui

ACTION_PREFIX = "Catmull-Digitize - "
MODIFIER_SETTINGS_KEY = "CatmullDigitize/modifierShortcuts/{}"

MODIFIER_KEYS = (Qt.Key.Key_Control, Qt.Key.Key_Shift, Qt.Key.Key_Alt)
KEY_TO_MODIFIER = {Qt.Key.Key_Control: Qt.KeyboardModifier.ControlModifier, Qt.Key.Key_Shift: Qt.KeyboardModifier.ShiftModifier,
                   Qt.Key.Key_Alt: Qt.KeyboardModifier.AltModifier}

# Keys sent by the numeric keypad when NumLock is active and Shift is held
NUMPAD_KEYS = (Qt.Key.Key_Insert, Qt.Key.Key_End, Qt.Key.Key_Down, Qt.Key.Key_PageDown, Qt.Key.Key_Left,
               Qt.Key.Key_Clear, Qt.Key.Key_Right, Qt.Key.Key_Home, Qt.Key.Key_Up, Qt.Key.Key_PageUp,
               Qt.Key.Key_Delete)

# Shortcuts the plugin refuses to take over
GENERIC_SHORTCUTS = ("Ctrl+A", "Ctrl+C", "Ctrl+V", "Ctrl+X", "Ctrl+Z", "Ctrl+Y")


def enum_value(value):
    """Integer value of a Qt enum or flag, with PyQt5 (int) and PyQt6 (Python enums)."""
    inner = getattr(value, "value", None)
    return inner if isinstance(inner, int) else int(value)


def native(sequence):
    """Return the native text of a QKeySequence (or of anything QKeySequence accepts)."""
    if not isinstance(sequence, (QKeySequence, str)):
        sequence = enum_value(sequence)
    if not isinstance(sequence, QKeySequence):
        sequence = QKeySequence(sequence)
    return sequence.toString(QKeySequence.SequenceFormat.NativeText)


def modifier_text(modifier):
    """Native text of a lone modifier, e.g. 'Ctrl+'."""
    return QKeySequence(enum_value(modifier)).toString(QKeySequence.SequenceFormat.NativeText)


MODIFIER_TEXTS = {}


def _modifier_texts():
    if not MODIFIER_TEXTS:
        for mod in (Qt.KeyboardModifier.ControlModifier, Qt.KeyboardModifier.ShiftModifier, Qt.KeyboardModifier.AltModifier):
            MODIFIER_TEXTS[modifier_text(mod)] = mod
    return MODIFIER_TEXTS


def is_modifier_only(text):
    """True if the shortcut text is made only of modifiers ('Ctrl+', 'Ctrl+Shift+', ...)."""
    if not text:
        return False
    # "Ctrl+", "Ctrl+Shift+" (or "⌃⇧" on macOS): only made of modifier texts
    pieces = [modifier_text(mod) for mod in
              (Qt.KeyboardModifier.ControlModifier, Qt.KeyboardModifier.ShiftModifier, Qt.KeyboardModifier.AltModifier, Qt.KeyboardModifier.MetaModifier)]
    pieces = sorted((p for p in pieces if p), key=len, reverse=True)
    rest = text
    while rest:
        for piece in pieces:
            if rest.startswith(piece):
                rest = rest[len(piece):]
                break
        else:
            return False
    return True


def modifier_of(text):
    """Qt.KeyboardModifier of a lone-modifier shortcut text, or None."""
    return _modifier_texts().get(text)


def translate_modifiers(state, text):
    """Port of QKeySequenceEdit's private translateModifiers()."""
    result = 0
    # Shift is only part of the sequence when it does not change the produced character
    if (state & Qt.KeyboardModifier.ShiftModifier) and (not text or not text[0].isprintable()
                                       or text[0].isalnum() or text[0].isspace()):
        result |= enum_value(Qt.Modifier.SHIFT)
    if state & Qt.KeyboardModifier.ControlModifier:
        result |= enum_value(Qt.Modifier.CTRL)
    if state & Qt.KeyboardModifier.AltModifier:
        result |= enum_value(Qt.Modifier.ALT)
    return result


def modifiers_sequence(key, modifiers):
    """Sequence of the modifiers held when a modifier key is pressed.
    Depending on the platform, the pressed modifier itself is not always in event.modifiers()."""
    state = enum_value(modifiers & ~Qt.KeyboardModifier.KeypadModifier)
    if key in KEY_TO_MODIFIER:
        state |= enum_value(KEY_TO_MODIFIER[key])
    return QKeySequence(state)


def sequence_from_event(event):
    """Native text of the shortcut typed in a QKeyEvent ('' if none)."""
    key = event.key()
    modifiers = event.modifiers()
    if key in (Qt.Key.Key_Meta, Qt.Key.Key_AltGr, Qt.Key.Key_unknown, 0):
        return ""
    if key in MODIFIER_KEYS:
        return modifiers_sequence(key, modifiers).toString(QKeySequence.SequenceFormat.NativeText)
    if key in NUMPAD_KEYS:
        text = QKeySequence(enum_value(modifiers & ~Qt.KeyboardModifier.KeypadModifier) | key).toString(QKeySequence.SequenceFormat.NativeText)
        return text.replace("Num+", "")
    return QKeySequence(key | translate_modifiers(modifiers, event.text())).toString(QKeySequence.SequenceFormat.NativeText)


# --- reading / writing the shortcut of one of our actions -------------------------

def _settings_key(action):
    return MODIFIER_SETTINGS_KEY.format(action.objectName())


def current_text(action):
    """Shortcut of an action as displayed in the settings dialog (modifier-only aware)."""
    text = native(action.shortcut())
    if text:
        return text
    settings = QgsSettings()
    key = _settings_key(action)
    if settings.contains(key):
        return settings.value(key, "", type=str)
    default = QgsGui.shortcutsManager().defaultKeySequence(action)
    return default if is_modifier_only(default) else ""


def default_text(action):
    return QgsGui.shortcutsManager().defaultKeySequence(action) or ""


def assign(action, text):
    """Give `text` as shortcut to `action`, persisting modifier-only shortcuts ourselves."""
    manager = QgsGui.shortcutsManager()
    settings = QgsSettings()
    if is_modifier_only(text):
        manager.setKeySequence(action, "")
        settings.setValue(_settings_key(action), text)
    else:
        manager.setKeySequence(action, text or "")
        if text or is_modifier_only(default_text(action)):
            # remember an explicit "no shortcut" for actions whose default is a modifier
            settings.setValue(_settings_key(action), text or "")
        else:
            settings.remove(_settings_key(action))


def clear_custom(action):
    QgsSettings().remove(_settings_key(action))


def display_name(target):
    """Human readable name of a QAction / QShortcut found in QgsShortcutsManager."""
    name = ""
    if hasattr(target, "text"):
        name = target.text().replace("&", "")
    if not name and hasattr(target, "whatsThis"):
        name = target.whatsThis()
    if not name:
        name = target.objectName()
    return name or "?"
