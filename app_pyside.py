#!/usr/bin/env python3
"""
Random Mail & User Generator
A simple tool for generating Gmail dot variants and random user data.

Author: fleur
License: CC BY-NC 4.0
"""

import os
import sys
import json
import random
import hashlib
import secrets
import string
import time
import uuid
import webbrowser
import urllib.request
from datetime import datetime
from typing import Optional

# High DPI support
os.environ["QT_ENABLE_HIGHDPI_SCALING"] = "1"
os.environ["QT_SCALE_FACTOR_ROUNDING_POLICY"] = "PassThrough"

from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QLineEdit, QFrame, QScrollArea,
    QTabWidget, QCheckBox, QComboBox, QSpinBox,
    QTreeWidget, QTreeWidgetItem, QHeaderView, QListWidget,
    QListWidgetItem, QAbstractItemView
)
from PySide6.QtCore import Qt, Signal, QTimer, QRect
from PySide6.QtGui import QIcon, QPixmap, QPainter, QCursor, QColor, QFont
from PySide6.QtSvg import QSvgRenderer

from generator import parse_email, normalize_local, is_gmail_domain, generate_variants
from storage import load_data, save_data, get_all_emails, ensure_data_dir, load_settings, save_settings


# ============== Theme Constants ==============

class Colors:
    """Dark theme colors."""
    BG = "#1a1a1a"
    BG_CARD = "#242424"
    BG_INPUT = "#2a2a2a"
    BG_HOVER = "#333333"
    BORDER = "#3a3a3a"
    TEXT = "#e0e0e0"
    TEXT_DIM = "#808080"
    TEXT_DISABLED = "#555555"
    ACCENT = "#9b7bcf"
    ACCENT_HOVER = "#b394e0"
    SUCCESS = "#81c784"
    WARNING = "#ffb74d"
    DANGER = "#cf6679"
    INFO = "#64b5f6"


class Spacing:
    """4px grid spacing system."""
    SM = 8
    MD = 12
    LG = 16
    XL = 24
    BUTTON_HEIGHT = 28
    BUTTON_WIDTH = 70
    INPUT_HEIGHT = 36
    CARD_PADDING = 12
    CARD_RADIUS = 8
    RADIUS_SM = 4
    RADIUS_MD = 6
    LAYOUT_MARGIN = 16
    LAYOUT_GAP = 12


# ============== SVG Icons ==============

COPY_ICON = '''<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
  <rect x="9" y="9" width="13" height="13" rx="2" ry="2"/>
  <path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/>
</svg>'''

DELETE_ICON = '''<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
  <polyline points="3 6 5 6 21 6"/>
  <path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"/>
</svg>'''

PLUS_ICON = '''<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
  <line x1="12" y1="5" x2="12" y2="19"/>
  <line x1="5" y1="12" x2="19" y2="12"/>
</svg>'''

REFRESH_ICON = '''<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
  <polyline points="23 4 23 10 17 10"/>
  <polyline points="1 20 1 14 7 14"/>
  <path d="M3.51 9a9 9 0 0 1 14.85-3.36L23 10M1 14l4.64 4.36A9 9 0 0 0 20.49 15"/>
</svg>'''

CHECK_ICON = '''<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
  <polyline points="20 6 9 17 4 12"/>
</svg>'''

INFO_ICON = '''<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
  <circle cx="12" cy="12" r="10"/>
  <line x1="12" y1="16" x2="12" y2="12"/>
  <line x1="12" y1="8" x2="12.01" y2="8"/>
</svg>'''


def create_svg_icon(svg_data: str, color: str, size: int = 16) -> QIcon:
    """Create icon from SVG with custom color."""
    svg_colored = svg_data.format(color=color)
    renderer = QSvgRenderer(svg_colored.encode())
    pixmap = QPixmap(size, size)
    pixmap.fill(Qt.transparent)
    painter = QPainter(pixmap)
    renderer.render(painter)
    painter.end()
    return QIcon(pixmap)


# ============== Button Styles ==============

def get_button_style(color: str, hover_bg: str = None) -> str:
    """Generate button style."""
    if hover_bg is None:
        hover_bg = "rgba(155, 123, 207, 0.15)"
    return f"""
        QPushButton {{
            background-color: transparent;
            color: {color};
            font-size: 11px;
            font-weight: bold;
            padding: 4px 8px;
            border: 1px solid {color};
            border-radius: {Spacing.RADIUS_SM}px;
            min-width: {Spacing.BUTTON_WIDTH}px;
            max-height: {Spacing.BUTTON_HEIGHT}px;
        }}
        QPushButton:hover {{
            background-color: {hover_bg};
        }}
        QPushButton:pressed {{
            background-color: rgba(155, 123, 207, 0.25);
        }}
        QPushButton:disabled {{
            color: {Colors.TEXT_DISABLED};
            border-color: {Colors.TEXT_DISABLED};
        }}
    """


STYLE_PRIMARY = get_button_style(Colors.ACCENT)
STYLE_SECONDARY = get_button_style(Colors.TEXT_DIM)
STYLE_DANGER = get_button_style(Colors.DANGER, "rgba(207, 102, 121, 0.15)")


# ============== Styled Components ==============

class PrimaryButton(QPushButton):
    """Purple accent button."""
    def __init__(self, text: str = "", parent=None):
        super().__init__(text, parent)
        self.setStyleSheet(STYLE_PRIMARY)
        self.setCursor(Qt.PointingHandCursor)


class SecondaryButton(QPushButton):
    """Gray outline button."""
    def __init__(self, text: str = "", parent=None):
        super().__init__(text, parent)
        self.setStyleSheet(STYLE_SECONDARY)
        self.setCursor(Qt.PointingHandCursor)


class DangerButton(QPushButton):
    """Red outline button."""
    def __init__(self, text: str = "", parent=None):
        super().__init__(text, parent)
        self.setStyleSheet(STYLE_DANGER)
        self.setCursor(Qt.PointingHandCursor)


class InputField(QLineEdit):
    """Styled text input."""
    def __init__(self, placeholder: str = "", parent=None):
        super().__init__(parent)
        self.setPlaceholderText(placeholder)
        self.setFixedHeight(Spacing.INPUT_HEIGHT)
        self.setStyleSheet(f"""
            QLineEdit {{
                background-color: {Colors.BG_INPUT};
                color: {Colors.TEXT};
                font-size: 13px;
                padding: 0 12px;
                border: 1px solid {Colors.BORDER};
                border-radius: {Spacing.RADIUS_SM}px;
            }}
            QLineEdit:focus {{
                border-color: {Colors.ACCENT};
            }}
            QLineEdit::placeholder {{
                color: {Colors.TEXT_DIM};
            }}
            QLineEdit:disabled {{
                color: {Colors.TEXT_DISABLED};
                background-color: {Colors.BG};
            }}
        """)


class InfoButton(QPushButton):
    """Small info button with tooltip on click."""
    _active_tooltip = None  # Class-level tracker for active tooltip
    
    def __init__(self, tooltip_text: str, parent=None):
        super().__init__("?", parent)
        self._tooltip_text = tooltip_text
        self.setFixedSize(16, 16)
        self.setStyleSheet(f"""
            QPushButton {{
                background-color: transparent;
                color: {Colors.ACCENT};
                font-size: 10px;
                font-weight: bold;
                border: 1px solid {Colors.ACCENT};
                border-radius: 8px;
            }}
            QPushButton:hover {{
                background-color: rgba(155, 123, 207, 0.2);
            }}
        """)
        self.setCursor(Qt.PointingHandCursor)
        self.clicked.connect(self.show_tooltip)
        self._tooltip_label = None
    
    @classmethod
    def close_active_tooltip(cls):
        """Close any active tooltip."""
        if cls._active_tooltip is not None:
            try:
                cls._active_tooltip.deleteLater()
            except RuntimeError:
                pass
            cls._active_tooltip = None
    
    def show_tooltip(self):
        """Show tooltip near button."""
        # Close any existing tooltip first
        InfoButton.close_active_tooltip()
        
        # If clicking same button that had tooltip open, just close it
        if self._tooltip_label is not None:
            self._tooltip_label = None
            return
        
        self._tooltip_label = QLabel(self._tooltip_text, self.window())
        self._tooltip_label.setStyleSheet(f"""
            background-color: {Colors.BG_CARD};
            color: {Colors.TEXT};
            font-size: 11px;
            padding: 6px 10px;
            border: 1px solid {Colors.ACCENT};
            border-radius: 4px;
        """)
        self._tooltip_label.adjustSize()
        
        # Position near button
        pos = self.mapToGlobal(self.rect().bottomLeft())
        pos = self.window().mapFromGlobal(pos)
        self._tooltip_label.move(pos.x(), pos.y() + 4)
        self._tooltip_label.show()
        
        # Track active tooltip
        InfoButton._active_tooltip = self._tooltip_label
        
        # Auto hide after 5 seconds
        QTimer.singleShot(5000, self._hide_tooltip)
        
        # Install event filter on window to catch clicks elsewhere
        self.window().installEventFilter(self)
    
    def eventFilter(self, obj, event):
        """Close tooltip when clicking elsewhere."""
        if event.type() == event.Type.MouseButtonPress:
            if self._tooltip_label is not None:
                # Check if click is outside tooltip and button
                click_pos = event.globalPosition().toPoint()
                tooltip_rect = self._tooltip_label.geometry()
                tooltip_global = QRect(
                    self.window().mapToGlobal(tooltip_rect.topLeft()),
                    tooltip_rect.size()
                )
                button_global = QRect(
                    self.mapToGlobal(self.rect().topLeft()),
                    self.size()
                )
                
                if not tooltip_global.contains(click_pos) and not button_global.contains(click_pos):
                    self._hide_tooltip()
                    self.window().removeEventFilter(self)
        return False
    
    def _hide_tooltip(self):
        """Safely hide tooltip."""
        if self._tooltip_label is not None:
            try:
                self._tooltip_label.deleteLater()
            except RuntimeError:
                pass
            self._tooltip_label = None
            InfoButton._active_tooltip = None
            try:
                self.window().removeEventFilter(self)
            except RuntimeError:
                pass


class Card(QFrame):
    """Dark card container."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setStyleSheet(f"""
            QFrame {{
                background-color: {Colors.BG_CARD};
                border: 1px solid {Colors.BORDER};
                border-radius: {Spacing.CARD_RADIUS}px;
            }}
            QLabel {{
                border: none;
                background: transparent;
            }}
        """)


class Toast(QLabel):
    """Pop-up notification."""
    TYPE_COLORS = {
        "success": Colors.SUCCESS,
        "error": Colors.DANGER,
        "warning": Colors.WARNING,
        "info": Colors.ACCENT,
    }

    def __init__(self, parent: QWidget, message: str, toast_type: str = "info", duration: int = 2500):
        super().__init__(message, parent)
        color = self.TYPE_COLORS.get(toast_type, Colors.ACCENT)
        self.setStyleSheet(f"""
            background-color: {Colors.BG_CARD};
            color: {color};
            font-size: 12px;
            font-weight: 600;
            padding: 10px 20px;
            border: 1px solid {color};
            border-radius: {Spacing.RADIUS_SM}px;
        """)
        self.setAlignment(Qt.AlignCenter)
        self.adjustSize()
        if duration > 0:
            QTimer.singleShot(duration, self.deleteLater)

    def show_at_bottom(self, margin: int = 20):
        """Show toast at bottom-center of parent."""
        if self.parent():
            parent_rect = self.parent().rect()
            x = (parent_rect.width() - self.width()) // 2
            y = parent_rect.height() - self.height() - margin
            self.move(x, y)
        self.show()
        self.raise_()


class ModalOverlay(QWidget):
    """Dark overlay with dialog box."""
    def __init__(self, parent: QWidget):
        super().__init__(parent)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setGeometry(parent.rect())
        self._callback = None
        
        self._bg = QWidget(self)
        self._bg.setGeometry(self.rect())
        self._bg.setStyleSheet("background-color: rgba(0, 0, 0, 0.6);")

    def show_confirm(self, title: str, message: str, danger: bool = False, callback=None):
        """Show confirmation dialog."""
        self._callback = callback
        self.show()
        self.raise_()
        
        border_color = Colors.DANGER if danger else Colors.ACCENT
        
        dialog = QFrame(self)
        dialog.setStyleSheet(f"""
            QFrame {{
                background-color: {Colors.BG_CARD};
                border: 2px solid {border_color};
                border-radius: 8px;
            }}
        """)
        dialog.setFixedSize(320, 140)
        dialog.move((self.width() - 320) // 2, (self.height() - 140) // 2)
        
        layout = QVBoxLayout(dialog)
        layout.setContentsMargins(20, 16, 20, 16)
        layout.setSpacing(Spacing.MD)
        
        title_lbl = QLabel(title)
        title_lbl.setStyleSheet(f"color: {Colors.TEXT}; font-size: 15px; font-weight: bold; border: none;")
        layout.addWidget(title_lbl)
        
        msg_lbl = QLabel(message)
        msg_lbl.setStyleSheet(f"color: {Colors.TEXT_DIM}; font-size: 13px; border: none;")
        msg_lbl.setWordWrap(True)
        layout.addWidget(msg_lbl)
        
        layout.addStretch()
        
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(Spacing.MD)
        btn_layout.addStretch()
        
        cancel_btn = SecondaryButton("Cancel")
        cancel_btn.clicked.connect(lambda: self._respond(False))
        btn_layout.addWidget(cancel_btn)
        
        confirm_btn = DangerButton("Delete") if danger else PrimaryButton("Confirm")
        confirm_btn.clicked.connect(lambda: self._respond(True))
        btn_layout.addWidget(confirm_btn)
        
        layout.addLayout(btn_layout)
        dialog.show()

    def show_input(self, title: str, placeholder: str = "", callback=None):
        """Show input dialog."""
        self._callback = callback
        self.show()
        self.raise_()
        
        dialog = QFrame(self)
        dialog.setStyleSheet(f"""
            QFrame {{
                background-color: {Colors.BG_CARD};
                border: 2px solid {Colors.ACCENT};
                border-radius: 8px;
            }}
        """)
        dialog.setFixedSize(360, 160)
        dialog.move((self.width() - 360) // 2, (self.height() - 160) // 2)
        
        layout = QVBoxLayout(dialog)
        layout.setContentsMargins(20, 16, 20, 16)
        layout.setSpacing(Spacing.MD)
        
        title_lbl = QLabel(title)
        title_lbl.setStyleSheet(f"color: {Colors.TEXT}; font-size: 15px; font-weight: bold; border: none;")
        layout.addWidget(title_lbl)
        
        self._input_field = InputField(placeholder)
        layout.addWidget(self._input_field)
        
        self._error_label = QLabel("")
        self._error_label.setStyleSheet(f"color: {Colors.DANGER}; font-size: 11px; border: none;")
        layout.addWidget(self._error_label)
        
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(Spacing.MD)
        btn_layout.addStretch()
        
        cancel_btn = SecondaryButton("Cancel")
        cancel_btn.clicked.connect(lambda: self._respond(None))
        btn_layout.addWidget(cancel_btn)
        
        save_btn = PrimaryButton("Save")
        save_btn.clicked.connect(lambda: self._respond(self._input_field.text().strip()))
        btn_layout.addWidget(save_btn)
        
        layout.addLayout(btn_layout)
        dialog.show()
        self._input_field.setFocus()

    def set_error(self, text: str):
        """Set error message on input dialog."""
        if hasattr(self, '_error_label'):
            self._error_label.setText(text)

    def show_email_input(self, title: str, placeholder: str = "", callback=None):
        """Show email input dialog with username length validation."""
        self._callback = callback
        self.show()
        self.raise_()
        
        dialog = QFrame(self)
        dialog.setStyleSheet(f"""
            QFrame {{
                background-color: {Colors.BG_CARD};
                border: 2px solid {Colors.ACCENT};
                border-radius: 8px;
            }}
        """)
        dialog.setFixedSize(360, 180)
        dialog.move((self.width() - 360) // 2, (self.height() - 180) // 2)
        
        layout = QVBoxLayout(dialog)
        layout.setContentsMargins(20, 16, 20, 16)
        layout.setSpacing(Spacing.SM)
        
        title_lbl = QLabel(title)
        title_lbl.setStyleSheet(f"color: {Colors.TEXT}; font-size: 15px; font-weight: bold; border: none;")
        layout.addWidget(title_lbl)
        
        # Hint label
        hint_lbl = QLabel("Max 16 chars before @")
        hint_lbl.setStyleSheet(f"color: {Colors.ACCENT}; font-size: 10px; border: none;")
        layout.addWidget(hint_lbl)
        
        self._input_field = InputField(placeholder)
        self._input_field.textChanged.connect(self._validate_email_input)
        layout.addWidget(self._input_field)
        
        self._error_label = QLabel("")
        self._error_label.setStyleSheet(f"color: {Colors.DANGER}; font-size: 11px; border: none;")
        layout.addWidget(self._error_label)
        
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(Spacing.MD)
        btn_layout.addStretch()
        
        cancel_btn = SecondaryButton("Cancel")
        cancel_btn.clicked.connect(lambda: self._respond(None))
        btn_layout.addWidget(cancel_btn)
        
        save_btn = PrimaryButton("Add")
        save_btn.clicked.connect(lambda: self._respond(self._input_field.text().strip()))
        btn_layout.addWidget(save_btn)
        
        layout.addLayout(btn_layout)
        dialog.show()
        self._input_field.setFocus()
        self._last_valid_email = ""

    def _validate_email_input(self, text):
        """Validate email input in real-time."""
        if '@' in text:
            local_part = text.split('@')[0]
        else:
            local_part = text
        
        # If local part exceeds 16 chars, revert to last valid
        if len(local_part) > 16:
            self._error_label.setText("Username limit exceeded! Max 16 chars before @")
            # Block by reverting
            self._input_field.blockSignals(True)
            self._input_field.setText(self._last_valid_email)
            self._input_field.blockSignals(False)
        else:
            self._error_label.setText("")
            self._last_valid_email = text

    def _respond(self, result):
        """Handle user response."""
        if self._callback:
            self._callback(result)
        # Only close on Cancel (None) - let callback decide to close on success
        if result is None:
            self.deleteLater()
        elif not hasattr(self, '_input_field'):
            # Confirm dialogs always close
            self.deleteLater()


# ============== User Store ==============

class UserStore:
    """Handles user data storage."""
    def __init__(self):
        self.file_path = os.path.join('data', 'saved_users.json')
        ensure_data_dir()

    def load_users(self):
        if os.path.exists(self.file_path):
            try:
                with open(self.file_path, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except (json.JSONDecodeError, FileNotFoundError):
                return []
        return []

    def save_users(self, users):
        with open(self.file_path, 'w', encoding='utf-8') as f:
            json.dump(users, f, indent=4, ensure_ascii=False)

    def find_duplicate(self, users, full_name, phone, country_nat):
        for user in users:
            if (user['full_name'] == full_name and 
                user['phone'] == phone and 
                user['country_nat'] == country_nat):
                return True
        return False


# ============== Scroll Style ==============

SCROLL_STYLE = f"""
    QScrollArea {{
        background-color: {Colors.BG};
        border: 1px solid {Colors.BORDER};
        border-radius: {Spacing.RADIUS_MD}px;
    }}
    QScrollBar:vertical {{
        background: transparent;
        width: 8px;
        margin: 4px 2px 4px 2px;
    }}
    QScrollBar::handle:vertical {{
        background: rgba(155, 123, 207, 0.4);
        border-radius: 4px;
        min-height: 30px;
    }}
    QScrollBar::handle:vertical:hover {{
        background: rgba(155, 123, 207, 0.6);
    }}
    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
        height: 0;
    }}
    QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {{
        background: transparent;
    }}
"""

LIST_STYLE = f"""
    QListWidget {{
        background-color: {Colors.BG_CARD};
        color: {Colors.TEXT};
        border: 1px solid {Colors.BORDER};
        border-radius: {Spacing.RADIUS_MD}px;
        outline: none;
        font-size: 12px;
    }}
    QListWidget::item {{
        padding: 8px 12px;
        border-bottom: 1px solid {Colors.BORDER};
    }}
    QListWidget::item:selected {{
        background-color: {Colors.ACCENT};
        color: white;
    }}
    QListWidget::item:hover:!selected {{
        background-color: {Colors.BG_HOVER};
    }}
    QScrollBar:vertical {{
        background: transparent;
        width: 8px;
        margin: 4px 2px;
    }}
    QScrollBar::handle:vertical {{
        background: rgba(155, 123, 207, 0.4);
        border-radius: 4px;
        min-height: 30px;
    }}
    QScrollBar::handle:vertical:hover {{
        background: rgba(155, 123, 207, 0.6);
    }}
    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0; }}
    QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {{ background: transparent; }}
"""

TREE_STYLE = f"""
    QTreeWidget {{
        background-color: {Colors.BG_CARD};
        color: {Colors.TEXT};
        border: 1px solid {Colors.BORDER};
        border-radius: {Spacing.RADIUS_MD}px;
        outline: none;
        font-size: 12px;
        gridline-color: {Colors.BORDER};
    }}
    QTreeWidget::item {{
        padding: 6px 8px;
        border-bottom: 1px solid {Colors.BORDER};
        min-height: 24px;
        max-height: 24px;
    }}
    QTreeWidget::item:selected {{
        background-color: {Colors.ACCENT};
        color: white;
    }}
    QTreeWidget::item:hover:!selected {{
        background-color: {Colors.BG_HOVER};
    }}
    QHeaderView {{
        background-color: {Colors.BG_INPUT};
    }}
    QHeaderView::section {{
        background-color: {Colors.BG_INPUT};
        color: {Colors.TEXT};
        font-weight: bold;
        font-size: 11px;
        padding: 8px 12px;
        border: none;
        border-bottom: 2px solid {Colors.ACCENT};
        border-right: 1px solid {Colors.BORDER};
    }}
    QHeaderView::section:last {{
        border-right: none;
    }}
    QScrollBar:vertical {{
        background: {Colors.BG_CARD};
        width: 8px;
        margin: 4px 2px;
        border-radius: 4px;
    }}
    QScrollBar::handle:vertical {{
        background: rgba(155, 123, 207, 0.4);
        border-radius: 4px;
        min-height: 30px;
    }}
    QScrollBar::handle:vertical:hover {{
        background: rgba(155, 123, 207, 0.6);
    }}
    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0; }}
    QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {{ background: transparent; }}
"""

COMBO_STYLE = f"""
    QComboBox {{
        background-color: {Colors.BG_INPUT};
        color: {Colors.TEXT};
        border: 1px solid {Colors.BORDER};
        border-radius: {Spacing.RADIUS_SM}px;
        padding: 6px 12px;
        min-width: 150px;
        font-size: 12px;
    }}
    QComboBox:hover {{
        border-color: {Colors.ACCENT};
    }}
    QComboBox::drop-down {{
        border: none;
        width: 24px;
    }}
    QComboBox::down-arrow {{
        width: 0;
        height: 0;
        border-left: 5px solid transparent;
        border-right: 5px solid transparent;
        border-top: 6px solid {Colors.TEXT_DIM};
    }}
    QComboBox QAbstractItemView {{
        background-color: {Colors.BG_CARD};
        color: {Colors.TEXT};
        border: 1px solid {Colors.BORDER};
        selection-background-color: {Colors.ACCENT};
        selection-color: white;
        outline: none;
        padding: 4px;
    }}
    QComboBox QAbstractItemView::item {{
        padding: 6px 12px;
        min-height: 24px;
    }}
    QComboBox QAbstractItemView::item:hover {{
        background-color: {Colors.BG_HOVER};
    }}
    QComboBox QAbstractItemView::item:selected {{
        background-color: {Colors.ACCENT};
        color: white;
    }}
    QComboBox QScrollBar:vertical {{
        background: {Colors.BG_CARD};
        width: 8px;
        margin: 4px 2px;
        border-radius: 4px;
    }}
    QComboBox QScrollBar::handle:vertical {{
        background: rgba(155, 123, 207, 0.5);
        border-radius: 4px;
        min-height: 30px;
    }}
    QComboBox QScrollBar::handle:vertical:hover {{
        background: rgba(155, 123, 207, 0.7);
    }}
    QComboBox QScrollBar::add-line:vertical, QComboBox QScrollBar::sub-line:vertical {{
        height: 0;
    }}
    QComboBox QScrollBar::add-page:vertical, QComboBox QScrollBar::sub-page:vertical {{
        background: transparent;
    }}
"""

# X SVG for checkbox - saved as temp file for Qt compatibility
import tempfile
import os

CHECKBOX_X_SVG_CONTENT = '''<svg xmlns="http://www.w3.org/2000/svg" width="10" height="10" viewBox="0 0 12 12">
<path d="M3 3L9 9M9 3L3 9" stroke="#9b7bcf" stroke-width="2" stroke-linecap="round"/>
</svg>'''

# Create temp SVG file
_temp_dir = tempfile.gettempdir()
_checkbox_svg_path = os.path.join(_temp_dir, "checkbox_x.svg").replace("\\", "/")
with open(_checkbox_svg_path, "w") as f:
    f.write(CHECKBOX_X_SVG_CONTENT)

CHECKBOX_STYLE = f"""
    QCheckBox {{
        color: {Colors.TEXT};
        font-size: 12px;
        spacing: 8px;
        background: transparent;
        padding: 4px;
    }}
    QCheckBox::indicator {{
        width: 16px;
        height: 16px;
        border: 2px solid {Colors.ACCENT};
        border-radius: 3px;
        background-color: transparent;
    }}
    QCheckBox::indicator:hover {{
        border-color: {Colors.ACCENT_HOVER};
        background-color: rgba(155, 123, 207, 0.15);
    }}
    QCheckBox::indicator:checked {{
        border-color: {Colors.ACCENT};
        background-color: transparent;
        image: url({_checkbox_svg_path});
    }}
    QCheckBox::indicator:disabled {{
        border-color: {Colors.TEXT_DISABLED};
        background-color: transparent;
    }}
"""

SPINBOX_STYLE = f"""
    QSpinBox {{
        background-color: {Colors.BG_INPUT};
        color: {Colors.TEXT};
        border: 1px solid {Colors.BORDER};
        border-radius: {Spacing.RADIUS_SM}px;
        padding: 4px 24px 4px 12px;
        font-size: 12px;
        min-width: 50px;
        selection-background-color: {Colors.ACCENT};
        selection-color: white;
    }}
    QSpinBox:hover {{
        border-color: {Colors.ACCENT};
    }}
    QSpinBox:focus {{
        border-color: {Colors.ACCENT};
    }}
    QSpinBox::up-button {{
        subcontrol-origin: border;
        subcontrol-position: top right;
        width: 18px;
        height: 50%;
        border: none;
        background: transparent;
    }}
    QSpinBox::down-button {{
        subcontrol-origin: border;
        subcontrol-position: bottom right;
        width: 18px;
        height: 50%;
        border: none;
        background: transparent;
    }}
    QSpinBox::up-arrow {{
        image: url(data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIxMCIgaGVpZ2h0PSI2IiB2aWV3Qm94PSIwIDAgMTAgNiI+PHBhdGggZD0iTTEgNUw1IDFMOSA1IiBzdHJva2U9IiM4ODg4ODgiIHN0cm9rZS13aWR0aD0iMS41IiBmaWxsPSJub25lIiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiLz48L3N2Zz4=);
        width: 10px;
        height: 6px;
    }}
    QSpinBox::down-arrow {{
        image: url(data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIxMCIgaGVpZ2h0PSI2IiB2aWV3Qm94PSIwIDAgMTAgNiI+PHBhdGggZD0iTTEgMUw1IDVMOSAxIiBzdHJva2U9IiM4ODg4ODgiIHN0cm9rZS13aWR0aD0iMS41IiBmaWxsPSJub25lIiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiLz48L3N2Zz4=);
        width: 10px;
        height: 6px;
    }}
    QSpinBox::up-arrow:hover {{
        image: url(data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIxMCIgaGVpZ2h0PSI2IiB2aWV3Qm94PSIwIDAgMTAgNiI+PHBhdGggZD0iTTEgNUw1IDFMOSA1IiBzdHJva2U9IiM5YjdiY2YiIHN0cm9rZS13aWR0aD0iMS41IiBmaWxsPSJub25lIiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiLz48L3N2Zz4=);
    }}
    QSpinBox::down-arrow:hover {{
        image: url(data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIxMCIgaGVpZ2h0PSI2IiB2aWV3Qm94PSIwIDAgMTAgNiI+PHBhdGggZD0iTTEgMUw1IDVMOSAxIiBzdHJva2U9IiM5YjdiY2YiIHN0cm9rZS13aWR0aD0iMS41IiBmaWxsPSJub25lIiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiLz48L3N2Zz4=);
    }}
"""

TAB_STYLE = f"""
    QTabWidget::pane {{
        border: none;
        background-color: {Colors.BG};
    }}
    QTabBar {{
        background-color: {Colors.BG};
    }}
    QTabBar::tab {{
        background-color: transparent;
        color: {Colors.ACCENT};
        font-size: 11px;
        font-weight: 600;
        padding: 8px 16px;
        border: 1px solid {Colors.ACCENT};
        border-radius: {Spacing.RADIUS_SM}px;
        margin: 8px 4px 8px 0px;
        min-width: 60px;
    }}
    QTabBar::tab:first {{
        margin-left: {Spacing.LAYOUT_MARGIN}px;
    }}
    QTabBar::tab:selected {{
        color: {Colors.BG};
        background-color: {Colors.ACCENT};
    }}
    QTabBar::tab:hover:!selected {{
        background-color: rgba(155, 123, 207, 0.15);
    }}
"""


# ============== Info Tab ==============

class InfoTab(QWidget):
    """About page."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_ui()

    def setup_ui(self):
        """Build layout."""
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(Spacing.LAYOUT_MARGIN, Spacing.LAYOUT_MARGIN,
                                       Spacing.LAYOUT_MARGIN, Spacing.LAYOUT_MARGIN)
        main_layout.setSpacing(Spacing.XL)

        # Header
        header = QLabel("Random Mail & User Generator")
        header.setStyleSheet(f"""
            color: {Colors.ACCENT};
            font-size: 28px;
            font-weight: bold;
            border: none;
            background: transparent;
        """)
        header.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(header)

        # Scroll Area for content
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet(f"""
            QScrollArea {{
                background-color: transparent;
                border: none;
            }}
            QScrollBar:vertical {{
                background: transparent;
                width: 8px;
                margin: 4px 2px 4px 2px;
            }}
            QScrollBar::handle:vertical {{
                background: rgba(155, 123, 207, 0.4);
                border-radius: 4px;
                min-height: 30px;
            }}
            QScrollBar::handle:vertical:hover {{
                background: rgba(155, 123, 207, 0.6);
            }}
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
                height: 0;
            }}
            QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {{
                background: transparent;
            }}
        """)
        
        # Content widget inside scroll
        content_widget = QWidget()
        content_widget.setStyleSheet("background: transparent;")
        content_layout = QVBoxLayout(content_widget)
        content_layout.setContentsMargins(0, 0, 8, 0)
        content_layout.setSpacing(Spacing.LG)

        # Description Card
        desc_card = Card()
        desc_layout = QVBoxLayout(desc_card)
        desc_layout.setContentsMargins(Spacing.XL, Spacing.XL, Spacing.XL, Spacing.XL)
        desc_layout.setSpacing(Spacing.LG)

        # Mail Generator Section
        mail_title = QLabel("Mail Dot Generator")
        mail_title.setStyleSheet(f"color: {Colors.ACCENT}; font-size: 16px; font-weight: bold; border: none; background: transparent;")
        desc_layout.addWidget(mail_title)

        mail_desc = QLabel(
            "Gmail ignores dots in email addresses. For example:\n"
            "john.doe@gmail.com = johndoe@gmail.com = j.o.h.n.d.o.e@gmail.com\n\n"
            "This tool generates all possible dot variations of your Gmail address, "
            "allowing you to use different versions for different services while "
            "receiving all emails in the same inbox.\n\n"
            "Features:\n"
            "  •  Add Gmail addresses (max 16 chars before @)\n"
            "  •  Auto-generate & cache all dot variants\n"
            "  •  Navigate variants: Prev / Next / Random / Jump to index\n"
            "  •  Mark variants as Used with timestamp\n"
            "  •  Multi-select with Shift/Ctrl + Click\n"
            "  •  Batch toggle Used state for selected variants\n"
            "  •  Copy current variant to clipboard\n"
            "  •  Delete single or multiple emails\n"
            "  •  Variants are cached in JSON for instant loading\n"
            "  •  Used count display per email"
        )
        mail_desc.setStyleSheet(f"color: {Colors.TEXT}; font-size: 12px; line-height: 1.5; border: none; background: transparent;")
        mail_desc.setWordWrap(True)
        desc_layout.addWidget(mail_desc)

        # Separator
        sep = QFrame()
        sep.setFrameShape(QFrame.HLine)
        sep.setStyleSheet(f"background-color: {Colors.BORDER}; border: none; max-height: 1px;")
        desc_layout.addWidget(sep)

        # User Generator Section
        user_title = QLabel("Random User Generator")
        user_title.setStyleSheet(f"color: {Colors.ACCENT}; font-size: 16px; font-weight: bold; border: none; background: transparent;")
        desc_layout.addWidget(user_title)

        user_desc = QLabel(
            "Generate realistic fake user data for testing using the "
            "randomuser.me API.\n\n"
            "Features:\n"
            "  •  Generate users from 20+ countries\n"
            "  •  Get name, surname, full name, address, phone\n"
            "  •  Filter by curated or all supported countries\n"
            "  •  Save generated users to local storage\n"
            "  •  Mark saved users as Used\n"
            "  •  Multi-select with Shift/Ctrl + Click\n"
            "  •  Batch toggle Used / Delete for selected users\n"
            "  •  Copy individual fields or full row\n"
            "  •  Double-click to load saved user into fields\n\n"
            "Password Generator:\n"
            "  •  Configurable length (8-64 chars)\n"
            "  •  Toggle uppercase, lowercase, digits, special chars\n"
            "  •  Cryptographically secure generation\n"
            "  •  Settings are saved automatically"
        )
        user_desc.setStyleSheet(f"color: {Colors.TEXT}; font-size: 12px; line-height: 1.4; border: none; background: transparent;")
        user_desc.setWordWrap(True)
        desc_layout.addWidget(user_desc)

        content_layout.addWidget(desc_card)
        content_layout.addStretch()
        
        scroll.setWidget(content_widget)
        main_layout.addWidget(scroll, 1)

        # Footer
        footer_layout = QVBoxLayout()
        footer_layout.setSpacing(4)
        
        # Author and version
        author_row = QHBoxLayout()
        author = QLabel("Created by fleur")
        author.setStyleSheet(f"color: {Colors.TEXT_DIM}; font-size: 11px; border: none; background: transparent;")
        author_row.addWidget(author)
        author_row.addStretch()
        version = QLabel("v1.0.0")
        version.setStyleSheet(f"color: {Colors.TEXT_DIM}; font-size: 11px; border: none; background: transparent;")
        author_row.addWidget(version)
        footer_layout.addLayout(author_row)
        
        # GitHub and license
        links_row = QHBoxLayout()
        github = QLabel("<a href='#' style='color: #9b7bcf; text-decoration: none;'>github.com/egeaytac-dev</a>")
        github.setStyleSheet(f"font-size: 11px; border: none; background: transparent;")
        github.setCursor(Qt.PointingHandCursor)
        github.mousePressEvent = lambda e: webbrowser.open("https://github.com/egeaytac-dev")
        links_row.addWidget(github)
        links_row.addStretch()
        license_lbl = QLabel("CC BY-NC 4.0")
        license_lbl.setStyleSheet(f"color: {Colors.TEXT_DIM}; font-size: 11px; border: none; background: transparent;")
        links_row.addWidget(license_lbl)
        footer_layout.addLayout(links_row)
        
        main_layout.addLayout(footer_layout)


# ============== Mail Tab ==============

class MailTab(QWidget):
    """Gmail dot variant generator."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        ensure_data_dir()
        self.current_data = None
        self.current_index = 0
        self.variants = []
        
        self.setup_ui()
        self.load_emails()

    def setup_ui(self):
        """Build layout."""
        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(Spacing.SM)

        # Left Panel - Email List
        left_panel = QFrame()
        left_panel.setFixedWidth(240)
        left_panel.setStyleSheet(f"background-color: {Colors.BG}; border: none;")
        left_layout = QVBoxLayout(left_panel)
        left_layout.setContentsMargins(Spacing.LAYOUT_MARGIN, Spacing.SM, Spacing.SM, Spacing.LAYOUT_MARGIN)
        left_layout.setSpacing(Spacing.SM)

        # Title with info
        title_row = QHBoxLayout()
        title = QLabel("Saved Emails")
        title.setStyleSheet(f"color: {Colors.TEXT}; font-size: 14px; font-weight: bold; border: none; background: transparent;")
        title_row.addWidget(title)
        info_btn = InfoButton("Shift/Ctrl+Click for multi-select")
        title_row.addWidget(info_btn)
        title_row.addStretch()
        left_layout.addLayout(title_row)

        # Email List
        self.email_list = QListWidget()
        self.email_list.setStyleSheet(LIST_STYLE)
        self.email_list.setSelectionMode(QAbstractItemView.ExtendedSelection)
        self.email_list.itemClicked.connect(self.on_email_click)
        self.email_list.itemSelectionChanged.connect(self.on_email_selection_changed)
        self._last_clicked_email = None
        left_layout.addWidget(self.email_list, 1)

        # Buttons
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(Spacing.SM)
        
        add_btn = PrimaryButton("+ Add")
        add_btn.clicked.connect(self.show_add_dialog)
        btn_layout.addWidget(add_btn)
        
        btn_layout.addStretch()
        
        delete_btn = DangerButton("Delete")
        delete_btn.clicked.connect(self.delete_email)
        btn_layout.addWidget(delete_btn)
        
        left_layout.addLayout(btn_layout)
        main_layout.addWidget(left_panel)

        # Right Panel - Details
        right_panel = QFrame()
        right_panel.setStyleSheet(f"background-color: {Colors.BG}; border: none;")
        right_layout = QVBoxLayout(right_panel)
        right_layout.setContentsMargins(Spacing.SM, Spacing.SM, Spacing.LAYOUT_MARGIN, Spacing.LAYOUT_MARGIN)
        right_layout.setSpacing(Spacing.LAYOUT_GAP)

        # Details Card
        details_card = Card()
        details_layout = QVBoxLayout(details_card)
        details_layout.setContentsMargins(Spacing.CARD_PADDING, Spacing.CARD_PADDING, 
                                          Spacing.CARD_PADDING, Spacing.CARD_PADDING)
        details_layout.setSpacing(6)

        # Info rows
        self.labels = {}
        info_items = [
            ("Original Email:", "original"),
            ("Domain:", "domain"),
            ("Normalized Local:", "normalized"),
            ("Total Variants:", "total"),
            ("Used:", "used_count"),
            ("Current Index:", "current_idx"),
        ]
        
        for label_text, key in info_items:
            row = QHBoxLayout()
            row.setSpacing(Spacing.SM)
            label = QLabel(label_text)
            label.setStyleSheet(f"color: {Colors.TEXT_DIM}; font-size: 12px; border: none; background: transparent;")
            label.setFixedWidth(120)
            row.addWidget(label)
            
            value = QLabel("")
            if key == "used_count":
                value.setStyleSheet(f"color: {Colors.SUCCESS}; font-size: 12px; font-weight: bold; border: none; background: transparent;")
            elif key == "current_idx":
                value.setStyleSheet(f"color: {Colors.INFO}; font-size: 12px; border: none; background: transparent;")
                value.setCursor(Qt.PointingHandCursor)
                value.mousePressEvent = self.edit_current_index
            else:
                value.setStyleSheet(f"color: {Colors.TEXT}; font-size: 12px; border: none; background: transparent;")
            row.addWidget(value, 1)
            self.labels[key] = value
            details_layout.addLayout(row)

        # Variant entry row
        variant_row = QHBoxLayout()
        variant_row.setSpacing(Spacing.SM)
        var_label = QLabel("Variant:")
        var_label.setStyleSheet(f"color: {Colors.TEXT_DIM}; font-size: 12px; border: none; background: transparent;")
        var_label.setFixedWidth(120)
        variant_row.addWidget(var_label)
        
        self.variant_entry = InputField()
        self.variant_entry.setReadOnly(True)
        variant_row.addWidget(self.variant_entry, 1)
        
        copy_btn = PrimaryButton("Copy")
        copy_btn.setFixedWidth(60)
        copy_btn.clicked.connect(self.copy_variant)
        variant_row.addWidget(copy_btn)
        details_layout.addLayout(variant_row)

        # Mark as used checkbox
        self.used_check = QCheckBox("Mark as Used")
        self.used_check.setStyleSheet(CHECKBOX_STYLE)
        self.used_check.stateChanged.connect(self.mark_used)
        details_layout.addWidget(self.used_check)

        # Warning label
        self.warning_label = QLabel("")
        self.warning_label.setStyleSheet(f"color: {Colors.DANGER}; font-size: 11px; border: none; background: transparent;")
        details_layout.addWidget(self.warning_label)

        # Info label
        info_label = QLabel("Note: Google Workspace may treat dots differently.")
        info_label.setStyleSheet(f"color: {Colors.INFO}; font-size: 11px; border: none; background: transparent;")
        details_layout.addWidget(info_label)

        # Navigation buttons
        nav_layout = QHBoxLayout()
        nav_layout.setSpacing(Spacing.SM)
        
        prev_btn = SecondaryButton("Prev")
        prev_btn.clicked.connect(self.prev_variant)
        nav_layout.addWidget(prev_btn)
        
        next_btn = SecondaryButton("Next")
        next_btn.clicked.connect(self.next_variant)
        nav_layout.addWidget(next_btn)
        
        random_btn = PrimaryButton("Random")
        random_btn.clicked.connect(self.random_variant)
        nav_layout.addWidget(random_btn)
        
        nav_layout.addStretch()
        details_layout.addLayout(nav_layout)

        right_layout.addWidget(details_card)

        # Variants Table
        table_header = QHBoxLayout()
        table_title = QLabel("All Variants")
        table_title.setStyleSheet(f"color: {Colors.TEXT}; font-size: 13px; font-weight: bold; border: none; background: transparent;")
        table_header.addWidget(table_title)
        variant_info_btn = InfoButton("Double-click to jump to variant")
        table_header.addWidget(variant_info_btn)
        table_header.addStretch()
        right_layout.addLayout(table_header)

        self.tree = QTreeWidget()
        self.tree.setStyleSheet(TREE_STYLE)
        self.tree.setHeaderLabels(["#", "Email Variant", "Used", "Date"])
        self.tree.setColumnWidth(0, 50)
        self.tree.setColumnWidth(1, 300)
        self.tree.setColumnWidth(2, 50)
        self.tree.setColumnWidth(3, 130)
        self.tree.setRootIsDecorated(False)
        self.tree.setAlternatingRowColors(False)
        self.tree.setSelectionMode(QAbstractItemView.ExtendedSelection)
        self.tree.itemClicked.connect(self.on_tree_click)
        self.tree.itemDoubleClicked.connect(self.on_tree_select)
        self.tree.itemSelectionChanged.connect(self.on_tree_selection_changed)
        self._last_clicked_variant = None
        right_layout.addWidget(self.tree, 1)

        main_layout.addWidget(right_panel, 1)

        # Index edit entry (hidden by default)
        self.index_entry = InputField()
        self.index_entry.setFixedWidth(80)
        self.index_entry.hide()
        self.index_entry.returnPressed.connect(self.save_current_index)
        self.editing_index = False

    def load_emails(self):
        """Load all saved emails into the list."""
        self.email_list.blockSignals(True)  # Prevent multiple selection events
        self.email_list.clear()
        emails = get_all_emails()
        for email in emails:
            item = QListWidgetItem(email)
            self.email_list.addItem(item)
        self.email_list.blockSignals(False)

    def on_email_click(self, item):
        """Handle email click - toggle selection on re-click."""
        email = item.text()
        modifiers = QApplication.keyboardModifiers()
        
        # Re-click on same item without modifiers = deselect
        if modifiers == Qt.NoModifier and email == self._last_clicked_email:
            self.email_list.clearSelection()
            self._last_clicked_email = None
            return
        
        self._last_clicked_email = email
        
        # Load email if single selection
        if len(self.email_list.selectedItems()) == 1:
            self.load_email(email)

    def on_email_selection_changed(self):
        """Handle selection change."""
        selected = self.email_list.selectedItems()
        if len(selected) == 1:
            self.load_email(selected[0].text())
        elif len(selected) == 0:
            self.clear_details()
            self.current_index = 0

    def on_email_select(self, item):
        """Handle email selection (legacy)."""
        email = item.text()
        self.load_email(email)

    def load_email(self, email):
        """Load email data and variants."""
        data = load_data(email)
        if data:
            self.current_data = data
            self.labels["original"].setText(data['original_email'])
            self.labels["domain"].setText(data['domain'])
            self.labels["normalized"].setText(data['normalized_local'])
            
            # Use cached variants if available, otherwise generate and cache
            if 'variants' in data and data['variants']:
                self.variants = data['variants']
            else:
                normalized = data['normalized_local']
                domain = data['domain']
                self.variants = generate_variants(normalized, domain)
                # Cache variants for future loads
                data['variants'] = self.variants
                save_data(data)
            
            total = len(self.variants)
            self.labels["total"].setText(str(total))
            
            self.update_used_count()
            self.current_index = data.get('current_index', 0)
            self.update_current()
            self.populate_tree()

    def update_used_count(self):
        """Update the used count display."""
        if self.current_data:
            used_data = self.current_data.get('used_indices', {})
            used_count = len(used_data) if isinstance(used_data, dict) else len(used_data)
            total = len(self.variants)
            self.labels["used_count"].setText(f"{used_count} / {total}")

    def is_index_used(self, index):
        """Check if index is marked as used."""
        used_data = self.current_data.get('used_indices', {})
        if isinstance(used_data, list):
            return index in used_data
        return str(index) in used_data

    def get_used_date(self, index):
        """Get the date when variant was marked as used."""
        used_data = self.current_data.get('used_indices', {})
        if isinstance(used_data, dict):
            return used_data.get(str(index), "")
        return ""

    def update_current(self):
        """Update current variant display."""
        if self.variants and self.current_data:
            variant = self.variants[self.current_index]
            self.variant_entry.setText(variant)
            self.labels["current_idx"].setText(f"{self.current_index + 1} / {len(self.variants)}")
            
            used = self.is_index_used(self.current_index)
            self.used_check.blockSignals(True)
            self.used_check.setChecked(used)
            self.used_check.blockSignals(False)
            
            if used:
                used_date = self.get_used_date(self.current_index)
                self.warning_label.setText(f"This variant is used! ({used_date})" if used_date else "This variant is used!")
                self.warning_label.setStyleSheet(f"color: {Colors.DANGER}; font-size: 11px; border: none; background: transparent;")
            else:
                self.warning_label.setText("")

    def mark_used(self):
        """Toggle used state for current variant(s)."""
        if not self.current_data:
            return
        
        # Check if multiple items selected in tree
        selected = self.tree.selectedItems()
        if len(selected) > 1:
            # Multi-select mode - toggle all selected
            used_data = self.current_data.get('used_indices', {})
            if isinstance(used_data, list):
                new_dict = {str(idx): "" for idx in used_data}
                self.current_data['used_indices'] = new_dict
                used_data = new_dict
            
            is_checked = self.used_check.isChecked()
            for item in selected:
                try:
                    index = int(item.text(0)) - 1
                    if is_checked:
                        if str(index) not in used_data:
                            used_data[str(index)] = datetime.now().strftime('%Y-%m-%d %H:%M')
                    else:
                        if str(index) in used_data:
                            del used_data[str(index)]
                except ValueError:
                    continue
            
            self.current_data['used_indices'] = used_data
            save_data(self.current_data)
            self.update_used_count()
            self.update_current()
            self.populate_tree()
            count = len(selected)
            self.show_toast(f"Toggled {count} variants", "success")
        else:
            # Single mode - toggle current index
            used_data = self.current_data.get('used_indices', {})
            if isinstance(used_data, list):
                new_dict = {str(idx): "" for idx in used_data}
                self.current_data['used_indices'] = new_dict
                used_data = new_dict
            
            if self.used_check.isChecked():
                if str(self.current_index) not in used_data:
                    used_data[str(self.current_index)] = datetime.now().strftime('%Y-%m-%d %H:%M')
            else:
                if str(self.current_index) in used_data:
                    del used_data[str(self.current_index)]
            
            self.current_data['used_indices'] = used_data
            save_data(self.current_data)
            self.update_used_count()
            self.update_current()
            self.populate_tree()

    def copy_variant(self):
        """Copy current variant to clipboard."""
        if not self.current_data:
            self.show_toast("Select mail first", "warning")
            return
        variant = self.variant_entry.text()
        if variant:
            QApplication.clipboard().setText(variant)
            self.show_toast("Copied!", "success")

    def prev_variant(self):
        """Go to previous variant."""
        if self.current_index > 0:
            self.current_index -= 1
            self.update_current()
            self.current_data['current_index'] = self.current_index
            save_data(self.current_data)

    def next_variant(self):
        """Go to next variant."""
        if self.variants and self.current_index < len(self.variants) - 1:
            self.current_index += 1
            self.update_current()
            self.current_data['current_index'] = self.current_index
            save_data(self.current_data)

    def random_variant(self):
        """Jump to a random unused variant."""
        if not self.current_data:
            return
        used_data = self.current_data.get('used_indices', {})
        if isinstance(used_data, list):
            used_indices = set(used_data)
        else:
            used_indices = set(int(k) for k in used_data.keys())
        available = [i for i in range(len(self.variants)) if i not in used_indices]
        if available:
            self.current_index = random.choice(available)
            self.update_current()
            self.current_data['current_index'] = self.current_index
            save_data(self.current_data)
        else:
            self.show_toast("All variants used!", "warning")

    def populate_tree(self):
        """Populate the variants table."""
        # Save current selection
        selected_indices = []
        for item in self.tree.selectedItems():
            try:
                selected_indices.append(int(item.text(0)) - 1)
            except ValueError:
                pass
        
        self.tree.blockSignals(True)  # Prevent events during rebuild
        self.tree.clear()
        limit = min(5000, len(self.variants))
        
        for i in range(limit):
            used = self.is_index_used(i)
            used_symbol = "●" if used else ""
            used_date = self.get_used_date(i) if used else ""
            item = QTreeWidgetItem([str(i + 1), self.variants[i], used_symbol, used_date])
            item.setTextAlignment(2, Qt.AlignCenter)
            if used:
                item.setForeground(2, QColor(Colors.SUCCESS))
            self.tree.addTopLevelItem(item)
        
        if len(self.variants) > limit:
            item = QTreeWidgetItem(["", f"Showing first {limit} of {len(self.variants)}", "", ""])
            self.tree.addTopLevelItem(item)
        
        # Restore selection
        for i in range(self.tree.topLevelItemCount()):
            item = self.tree.topLevelItem(i)
            try:
                idx = int(item.text(0)) - 1
                if idx in selected_indices:
                    item.setSelected(True)
            except ValueError:
                pass
        
        self.tree.blockSignals(False)

    def on_tree_click(self, item, column):
        """Handle click on tree item - toggle deselection."""
        try:
            variant_idx = int(item.text(0)) - 1
            modifiers = QApplication.keyboardModifiers()
            
            # Re-click on same item without modifiers = deselect
            if modifiers == Qt.NoModifier and variant_idx == self._last_clicked_variant:
                self.tree.clearSelection()
                self._last_clicked_variant = None
                return
            
            self._last_clicked_variant = variant_idx
        except ValueError:
            pass

    def on_tree_select(self, item, column):
        """Handle double-click on tree item."""
        try:
            index = int(item.text(0)) - 1
            if 0 <= index < len(self.variants):
                self.current_index = index
                self.update_current()
                self.current_data['current_index'] = self.current_index
                save_data(self.current_data)
        except ValueError:
            pass

    def on_tree_selection_changed(self):
        """Update current index based on tree selection."""
        selected = self.tree.selectedItems()
        if len(selected) == 1:
            try:
                index = int(selected[0].text(0)) - 1
                if 0 <= index < len(self.variants):
                    self.current_index = index
                    self.update_current()
            except ValueError:
                pass
        elif len(selected) == 0 and self.current_data:
            # No selection - reset to saved index or 0
            self.current_index = self.current_data.get('current_index', 0)
            self.update_current()

    def show_add_dialog(self):
        """Show add email dialog."""
        overlay = ModalOverlay(self.window())
        overlay.show_email_input("Add New Email", "Enter email address...", callback=self.add_email)
        self._current_overlay = overlay

    def add_email(self, email):
        """Add a new email with validation."""
        # Cancel clicked
        if email is None:
            return
        
        # Empty input - show error but don't close
        if not email or not email.strip():
            if hasattr(self, '_current_overlay'):
                self._current_overlay.set_error("Please enter an email")
            return
        
        email = email.strip()
        
        # Email validation - show error but don't close
        if '@' not in email:
            if hasattr(self, '_current_overlay'):
                self._current_overlay.set_error("Invalid: missing @")
            return
        
        parts = email.split('@')
        if len(parts) != 2:
            if hasattr(self, '_current_overlay'):
                self._current_overlay.set_error("Invalid email format")
            return
        
        local, domain = parts
        
        if not local:
            if hasattr(self, '_current_overlay'):
                self._current_overlay.set_error("Invalid: empty local part")
            return
        
        if not domain:
            if hasattr(self, '_current_overlay'):
                self._current_overlay.set_error("Invalid: empty domain")
            return
        
        if '.' not in domain:
            if hasattr(self, '_current_overlay'):
                self._current_overlay.set_error("Invalid: domain needs a dot")
            return
        
        # Local part must be at least 2 chars for dot variants
        if len(local) < 2:
            if hasattr(self, '_current_overlay'):
                self._current_overlay.set_error("Too short for dot variants")
            return
        
        # Limit local part length (2^15 = 32K variants max)
        if len(local) > 16:
            if hasattr(self, '_current_overlay'):
                self._current_overlay.set_error("Max 16 chars before @ (too many variants)")
            return
        
        try:
            local, domain = parse_email(email)
            normalized = normalize_local(local)
            existing = load_data(email)
            if existing:
                if hasattr(self, '_current_overlay'):
                    self._current_overlay.set_error("Email already exists")
                return
            data = {
                "original_email": email,
                "domain": domain,
                "normalized_local": normalized,
                "created_at": datetime.now().isoformat(),
                "current_index": 0,
                "used_indices": {},
                "notes": "",
                "variants": generate_variants(normalized, domain)  # Cache variants
            }
            save_data(data)
            self.load_emails()
            # Select the new email
            for i in range(self.email_list.count()):
                if self.email_list.item(i).text() == email:
                    self.email_list.setCurrentRow(i)
                    self.load_email(email)
                    break
            if hasattr(self, '_current_overlay'):
                self._current_overlay.deleteLater()
            self.show_toast("Email added!", "success")
        except ValueError as e:
            if hasattr(self, '_current_overlay'):
                self._current_overlay.set_error(str(e))

    def delete_email(self):
        """Delete selected email(s)."""
        selected = self.email_list.selectedItems()
        if not selected:
            self.show_toast("Please select an email", "warning")
            return
        
        emails = [item.text() for item in selected]
        count = len(emails)
        
        if count == 1:
            msg = f"Delete '{emails[0]}' and all its data?"
        else:
            msg = f"Delete {count} selected emails and all their data?"
        
        overlay = ModalOverlay(self.window())
        overlay.show_confirm(
            "Delete Email" if count == 1 else "Delete Emails",
            msg,
            danger=True,
            callback=lambda result: self._confirm_delete_multiple(result, emails)
        )

    def _confirm_delete_multiple(self, result, emails):
        """Handle multiple delete confirmation."""
        if result:
            for email in emails:
                hash_obj = hashlib.sha1(email.encode('utf-8'))
                file_path = os.path.join('data', hash_obj.hexdigest() + '.json')
                if os.path.exists(file_path):
                    os.remove(file_path)
            self.load_emails()
            self.clear_details()
            count = len(emails)
            self.show_toast(f"{count} email(s) deleted", "success")

    def clear_details(self):
        """Clear all details."""
        for key in self.labels:
            self.labels[key].setText("")
        self.variant_entry.setText("")
        self.used_check.setChecked(False)
        self.warning_label.setText("")
        self.tree.clear()
        self.current_data = None
        self.variants = []

    def edit_current_index(self, event):
        """Enable index editing."""
        if not self.current_data or not self.variants or self.editing_index:
            return
        # Show input dialog for index
        overlay = ModalOverlay(self.window())
        overlay.show_input("Jump to Index", f"Enter index (1-{len(self.variants)})...", 
                          callback=self._save_index_from_dialog)

    def _save_index_from_dialog(self, value):
        """Save index from dialog."""
        if value:
            try:
                new_index = int(value) - 1
                if 0 <= new_index < len(self.variants):
                    self.current_index = new_index
                    self.update_current()
                    self.current_data['current_index'] = self.current_index
                    save_data(self.current_data)
                    self.populate_tree()
                else:
                    self.show_toast("Invalid index!", "error")
            except ValueError:
                self.show_toast("Invalid number!", "error")

    def save_current_index(self):
        """Save edited index."""
        pass  # Handled by dialog now

    def show_toast(self, message, toast_type="info"):
        """Show a toast notification (replaces existing)."""
        if hasattr(self, '_current_toast') and self._current_toast:
            try:
                self._current_toast.deleteLater()
            except RuntimeError:
                pass
        self._current_toast = Toast(self.window(), message, toast_type)
        self._current_toast.show_at_bottom()


# ============== User Tab ==============

class UserTab(QWidget):
    """Random user data generator."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.user_store = UserStore()
        self.users = self.user_store.load_users()
        
        self.all_countries = {
            'AU': 'Australia', 'BR': 'Brazil', 'CA': 'Canada', 'CH': 'Switzerland',
            'DE': 'Germany', 'DK': 'Denmark', 'ES': 'Spain', 'FI': 'Finland',
            'FR': 'France', 'GB': 'United Kingdom', 'IE': 'Ireland', 'IN': 'India',
            'IR': 'Iran', 'MX': 'Mexico', 'NL': 'Netherlands', 'NO': 'Norway',
            'NZ': 'New Zealand', 'RS': 'Serbia', 'TR': 'Turkey', 'UA': 'Ukraine', 'US': 'United States'
        }
        self.curated_countries = ['US', 'GB', 'DE', 'FR', 'NL', 'CH', 'DK', 'NO', 'FI', 'ES', 'IE', 'TR']
        self.selected_user_id = None
        
        self.setup_ui()
        self.load_saved_settings()

    def setup_ui(self):
        """Build layout."""
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(Spacing.LAYOUT_MARGIN, Spacing.SM, 
                                       Spacing.LAYOUT_MARGIN, Spacing.LAYOUT_MARGIN)
        main_layout.setSpacing(Spacing.LAYOUT_GAP)

        # Top Controls Card
        controls_card = Card()
        controls_layout = QHBoxLayout(controls_card)
        controls_layout.setContentsMargins(Spacing.CARD_PADDING, Spacing.CARD_PADDING,
                                           Spacing.CARD_PADDING, Spacing.CARD_PADDING)
        controls_layout.setSpacing(Spacing.MD)

        # Country selection
        country_label = QLabel("Country:")
        country_label.setStyleSheet(f"color: {Colors.TEXT}; font-size: 12px; border: none; background: transparent;")
        controls_layout.addWidget(country_label)

        self.country_combo = QComboBox()
        self.country_combo.setStyleSheet(COMBO_STYLE)
        controls_layout.addWidget(self.country_combo)

        # Show all checkbox
        self.show_all_check = QCheckBox("Show all supported")
        self.show_all_check.setStyleSheet(CHECKBOX_STYLE)
        self.show_all_check.stateChanged.connect(self.update_country_list)
        controls_layout.addWidget(self.show_all_check)

        controls_layout.addStretch()

        # Generate button
        generate_btn = PrimaryButton("Generate User")
        generate_btn.clicked.connect(self.generate_user)
        controls_layout.addWidget(generate_btn)

        # Status label
        self.status_label = QLabel("")
        self.status_label.setStyleSheet(f"color: {Colors.TEXT_DIM}; font-size: 11px; border: none; background: transparent;")
        controls_layout.addWidget(self.status_label)

        main_layout.addWidget(controls_card)

        # Fields Card
        fields_card = Card()
        fields_layout = QVBoxLayout(fields_card)
        fields_layout.setContentsMargins(Spacing.CARD_PADDING, Spacing.CARD_PADDING,
                                         Spacing.CARD_PADDING, Spacing.CARD_PADDING)
        fields_layout.setSpacing(Spacing.SM)

        self.fields = {}
        field_names = ['Country', 'Name', 'Surname', 'Full Name', 'Address', 'Phone']
        
        for name in field_names:
            row = QHBoxLayout()
            row.setSpacing(Spacing.SM)
            
            label = QLabel(f"{name}:")
            label.setStyleSheet(f"color: {Colors.TEXT_DIM}; font-size: 12px; border: none; background: transparent;")
            label.setFixedWidth(80)
            row.addWidget(label)
            
            entry = InputField()
            row.addWidget(entry, 1)
            
            copy_btn = SecondaryButton("Copy")
            copy_btn.setFixedWidth(60)
            copy_btn.clicked.connect(lambda checked, n=name: self.copy_field(n))
            row.addWidget(copy_btn)
            
            self.fields[name] = entry
            fields_layout.addLayout(row)

        # Password row
        pwd_row = QHBoxLayout()
        pwd_row.setSpacing(Spacing.SM)
        
        pwd_label = QLabel("Password:")
        pwd_label.setStyleSheet(f"color: {Colors.TEXT_DIM}; font-size: 12px; border: none; background: transparent;")
        pwd_label.setFixedWidth(80)
        pwd_row.addWidget(pwd_label)
        
        self.password_entry = InputField()
        pwd_row.addWidget(self.password_entry, 1)
        
        gen_pwd_btn = PrimaryButton("Generate")
        gen_pwd_btn.setFixedWidth(80)
        gen_pwd_btn.clicked.connect(self.generate_password)
        pwd_row.addWidget(gen_pwd_btn)
        
        copy_pwd_btn = SecondaryButton("Copy")
        copy_pwd_btn.setFixedWidth(60)
        copy_pwd_btn.clicked.connect(lambda: self.copy_field('Password'))
        pwd_row.addWidget(copy_pwd_btn)
        
        fields_layout.addLayout(pwd_row)

        # Password options row - aligned with other fields
        options_row = QHBoxLayout()
        options_row.setSpacing(Spacing.SM)
        
        # Label aligned with other field labels
        length_label = QLabel("Length:")
        length_label.setStyleSheet(f"color: {Colors.ACCENT}; font-size: 12px; font-weight: bold; border: none; background: transparent;")
        length_label.setFixedWidth(80)
        options_row.addWidget(length_label)
        
        # Simple number input instead of spinbox
        self.length_input = QLineEdit()
        self.length_input.setStyleSheet(f"""
            QLineEdit {{
                background-color: {Colors.BG_INPUT};
                color: {Colors.TEXT};
                font-size: 12px;
                padding: 2px 6px;
                border: 1px solid {Colors.BORDER};
                border-radius: {Spacing.RADIUS_SM}px;
                selection-background-color: {Colors.ACCENT};
                selection-color: white;
            }}
            QLineEdit:focus {{
                border-color: {Colors.ACCENT};
            }}
        """)
        self.length_input.setFixedWidth(36)
        self.length_input.setFixedHeight(24)
        self.length_input.setMaxLength(2)
        self.length_input.setAlignment(Qt.AlignCenter)
        self.length_input.setText("12")
        self.length_input.textChanged.connect(self.save_password_settings)
        options_row.addWidget(self.length_input)
        
        # Hint right after input
        hint_label = QLabel("8-64")
        hint_label.setStyleSheet(f"color: {Colors.ACCENT}; font-size: 10px; border: none; background: transparent;")
        options_row.addWidget(hint_label)
        
        options_row.addSpacing(12)
        
        self.upper_check = QCheckBox("Upper")
        self.upper_check.setStyleSheet(CHECKBOX_STYLE)
        self.upper_check.setChecked(True)
        self.upper_check.stateChanged.connect(self.save_password_settings)
        options_row.addWidget(self.upper_check)
        
        self.lower_check = QCheckBox("Lower")
        self.lower_check.setStyleSheet(CHECKBOX_STYLE)
        self.lower_check.setChecked(True)
        self.lower_check.stateChanged.connect(self.save_password_settings)
        options_row.addWidget(self.lower_check)
        
        self.digits_check = QCheckBox("Digits")
        self.digits_check.setStyleSheet(CHECKBOX_STYLE)
        self.digits_check.setChecked(True)
        self.digits_check.stateChanged.connect(self.save_password_settings)
        options_row.addWidget(self.digits_check)
        
        self.special_check = QCheckBox("Special")
        self.special_check.setStyleSheet(CHECKBOX_STYLE)
        self.special_check.setChecked(True)
        self.special_check.stateChanged.connect(self.save_password_settings)
        options_row.addWidget(self.special_check)
        
        options_row.addStretch()
        fields_layout.addLayout(options_row)

        main_layout.addWidget(fields_card)

        # Saved Users Section
        saved_header = QHBoxLayout()
        saved_header.setSpacing(Spacing.SM)
        
        saved_title = QLabel("Saved Users")
        saved_title.setStyleSheet(f"color: {Colors.TEXT}; font-size: 14px; font-weight: bold; border: none; background: transparent;")
        saved_header.addWidget(saved_title)
        
        users_info_btn = InfoButton("Shift/Ctrl+Click for multi-select")
        saved_header.addWidget(users_info_btn)
        
        saved_header.addStretch()
        
        save_btn = PrimaryButton("Save Current")
        save_btn.clicked.connect(self.save_current_user)
        saved_header.addWidget(save_btn)
        
        delete_btn = DangerButton("Delete")
        delete_btn.clicked.connect(self.delete_selected_user)
        saved_header.addWidget(delete_btn)
        
        toggle_btn = SecondaryButton("Toggle Used")
        toggle_btn.clicked.connect(self.toggle_selected_used)
        saved_header.addWidget(toggle_btn)
        
        copy_row_btn = SecondaryButton("Copy Row")
        copy_row_btn.clicked.connect(self.copy_full_row)
        saved_header.addWidget(copy_row_btn)
        
        main_layout.addLayout(saved_header)

        # Users Tree
        self.users_tree = QTreeWidget()
        self.users_tree.setStyleSheet(TREE_STYLE)
        self.users_tree.setHeaderLabels(["Used", "Country", "Full Name", "Address", "Phone", "Created"])
        self.users_tree.setColumnWidth(0, 50)
        self.users_tree.setColumnWidth(1, 100)
        self.users_tree.setColumnWidth(2, 140)
        self.users_tree.setColumnWidth(3, 280)
        self.users_tree.setColumnWidth(4, 120)
        self.users_tree.setColumnWidth(5, 100)
        self.users_tree.setRootIsDecorated(False)
        self.users_tree.setSelectionMode(QAbstractItemView.ExtendedSelection)
        self.users_tree.itemClicked.connect(self.on_user_click)
        self.users_tree.itemDoubleClicked.connect(self.on_user_double_click)
        self._last_clicked_user = None
        main_layout.addWidget(self.users_tree, 1)

        self.update_country_list()
        self.populate_users_table()

    def load_saved_settings(self):
        """Load saved settings."""
        try:
            settings = load_settings()
            self.show_all_check.setChecked(settings.get('show_all_supported', False))
            self.length_input.setText(str(settings.get('password_length', 12)))
            self.upper_check.setChecked(settings.get('password_upper', True))
            self.lower_check.setChecked(settings.get('password_lower', True))
            self.digits_check.setChecked(settings.get('password_digits', True))
            self.special_check.setChecked(settings.get('password_special', True))
            self.update_country_list()
        except Exception:
            pass

    def save_password_settings(self):
        """Save password settings."""
        try:
            settings = load_settings()
            # Parse length with validation
            try:
                length = int(self.length_input.text())
                length = max(8, min(64, length))  # Clamp to 8-64
            except ValueError:
                length = 12
            settings['password_length'] = length
            settings['password_upper'] = self.upper_check.isChecked()
            settings['password_lower'] = self.lower_check.isChecked()
            settings['password_digits'] = self.digits_check.isChecked()
            settings['password_special'] = self.special_check.isChecked()
            save_settings(settings)
        except Exception:
            pass

    def update_country_list(self):
        """Update country dropdown."""
        self.country_combo.clear()
        if self.show_all_check.isChecked():
            countries = [(code, name) for code, name in self.all_countries.items()]
        else:
            countries = [(code, self.all_countries[code]) for code in self.curated_countries]
        countries.sort(key=lambda x: x[1])
        for code, name in countries:
            self.country_combo.addItem(f"{name} ({code})", code)
        
        try:
            settings = load_settings()
            settings['show_all_supported'] = self.show_all_check.isChecked()
            save_settings(settings)
        except Exception:
            pass

    def generate_user(self):
        """Generate random user from API."""
        nat = self.country_combo.currentData()
        if not nat:
            self.show_toast("Select a country", "warning")
            return

        self.status_label.setText("Generating...")
        self.status_label.setStyleSheet(f"color: {Colors.WARNING}; font-size: 11px; border: none; background: transparent;")
        QApplication.processEvents()

        try:
            url = f"https://randomuser.me/api/?results=1&nat={nat}"
            with urllib.request.urlopen(url, timeout=10) as response:
                data = json.loads(response.read().decode('utf-8'))
                user = data['results'][0]

                self.fields['Country'].setText(user['location']['country'])
                self.fields['Name'].setText(user['name']['first'])
                self.fields['Surname'].setText(user['name']['last'])
                self.fields['Full Name'].setText(f"{user['name']['first']} {user['name']['last']}")
                
                loc = user['location']
                address = f"{loc['street']['number']} {loc['street']['name']}, {loc['city']}, {loc['state']}, {loc['postcode']}"
                self.fields['Address'].setText(address)
                
                phone = user.get('phone') or user.get('cell', '')
                self.fields['Phone'].setText(phone)

                self.status_label.setText("Generated!")
                self.status_label.setStyleSheet(f"color: {Colors.SUCCESS}; font-size: 11px; border: none; background: transparent;")
                self.show_toast("User generated!", "success")

        except Exception as e:
            self.status_label.setText(f"Error: {str(e)[:30]}")
            self.status_label.setStyleSheet(f"color: {Colors.DANGER}; font-size: 11px; border: none; background: transparent;")
            self.show_toast("API error!", "error")

    def copy_field(self, field_name):
        """Copy field to clipboard."""
        if field_name == 'Password':
            text = self.password_entry.text()
            if not text:
                self.show_toast("Generate password first", "warning")
                return
        else:
            text = self.fields[field_name].text()
            if not text:
                self.show_toast("Generate user first", "warning")
                return
        QApplication.clipboard().setText(text)
        self.show_toast(f"{field_name} copied!", "success")

    def generate_password(self):
        """Generate random password."""
        try:
            length = int(self.length_input.text())
            length = max(8, min(64, length))  # Clamp to 8-64
        except ValueError:
            length = 12
        
        chars = ''
        if self.upper_check.isChecked():
            chars += string.ascii_uppercase
        if self.lower_check.isChecked():
            chars += string.ascii_lowercase
        if self.digits_check.isChecked():
            chars += string.digits
        if self.special_check.isChecked():
            chars += string.punctuation
        
        if not chars:
            self.show_toast("Select at least one option", "warning")
            return
        
        password = ''.join(secrets.choice(chars) for _ in range(length))
        self.password_entry.setText(password)
        self.save_password_settings()

    def save_current_user(self):
        """Save current user to storage."""
        country = self.fields['Country'].text()
        name = self.fields['Name'].text()
        surname = self.fields['Surname'].text()
        full_name = self.fields['Full Name'].text()
        address = self.fields['Address'].text()
        phone = self.fields['Phone'].text()

        if not all([country, name, surname, full_name, address, phone]):
            self.show_toast("No user data to save", "warning")
            return

        nat = self.country_combo.currentData() or ''

        if self.user_store.find_duplicate(self.users, full_name, phone, nat):
            self.show_toast("User already saved", "warning")
            return

        user_record = {
            "id": str(uuid.uuid4()),
            "used": False,
            "country_nat": nat,
            "country_name": country,
            "name": name,
            "surname": surname,
            "full_name": full_name,
            "address": address,
            "phone": phone,
            "created_at": datetime.now().isoformat()
        }

        self.users.append(user_record)
        self.user_store.save_users(self.users)
        self.populate_users_table()
        self.show_toast("User saved!", "success")

    def populate_users_table(self):
        """Populate users table."""
        # Save current selection
        selected_ids = [item.data(0, Qt.UserRole) for item in self.users_tree.selectedItems()]
        
        self.users_tree.blockSignals(True)  # Prevent events during rebuild
        self.users_tree.clear()
        for user in self.users:
            used_symbol = "●" if user['used'] else ""
            item = QTreeWidgetItem([
                used_symbol,
                user['country_name'][:15],
                user['full_name'][:20],
                user['address'][:45],
                user['phone'][:15],
                user['created_at'][:10]
            ])
            item.setData(0, Qt.UserRole, user['id'])
            item.setTextAlignment(0, Qt.AlignCenter)
            if user['used']:
                item.setForeground(0, QColor(Colors.SUCCESS))
            self.users_tree.addTopLevelItem(item)
        
        # Restore selection
        for i in range(self.users_tree.topLevelItemCount()):
            item = self.users_tree.topLevelItem(i)
            if item.data(0, Qt.UserRole) in selected_ids:
                item.setSelected(True)
        
        self.users_tree.blockSignals(False)

    def on_user_click(self, item, column):
        """Handle user row click - toggle deselection on re-click."""
        user_id = item.data(0, Qt.UserRole)
        modifiers = QApplication.keyboardModifiers()
        
        # Re-click on same item without modifiers = deselect
        if modifiers == Qt.NoModifier and user_id == self._last_clicked_user:
            self.users_tree.clearSelection()
            self._last_clicked_user = None
            self.selected_user_id = None
            return
        
        self._last_clicked_user = user_id
        self.selected_user_id = user_id

    def on_user_double_click(self, item, column):
        """Handle user row double-click to load into fields."""
        user_id = item.data(0, Qt.UserRole)
        self.select_user(user_id)

    def select_user(self, user_id):
        """Load user data into fields."""
        self.selected_user_id = user_id
        user = next((u for u in self.users if u['id'] == user_id), None)
        if user:
            self.fields['Country'].setText(user['country_name'])
            self.fields['Name'].setText(user['name'])
            self.fields['Surname'].setText(user['surname'])
            self.fields['Full Name'].setText(user['full_name'])
            self.fields['Address'].setText(user['address'])
            self.fields['Phone'].setText(user['phone'])

    def toggle_selected_used(self):
        """Toggle used state for selected user(s)."""
        selected = self.users_tree.selectedItems()
        if not selected:
            self.show_toast("Please select a user", "warning")
            return
        
        user_ids = [item.data(0, Qt.UserRole) for item in selected]
        for user_id in user_ids:
            user = next((u for u in self.users if u['id'] == user_id), None)
            if user:
                user['used'] = not user['used']
        
        self.user_store.save_users(self.users)
        self.populate_users_table()
        count = len(user_ids)
        self.show_toast(f"Toggled {count} user(s)", "success")

    def delete_selected_user(self):
        """Delete selected user(s)."""
        selected = self.users_tree.selectedItems()
        if not selected:
            self.show_toast("Please select a user", "warning")
            return
        
        user_ids = [item.data(0, Qt.UserRole) for item in selected]
        count = len(user_ids)
        
        if count == 1:
            msg = "Delete this user permanently?"
        else:
            msg = f"Delete {count} selected users permanently?"
        
        overlay = ModalOverlay(self.window())
        overlay.show_confirm(
            "Delete User" if count == 1 else "Delete Users",
            msg,
            danger=True,
            callback=lambda result: self._confirm_delete_users(result, user_ids)
        )

    def _confirm_delete_users(self, result, user_ids):
        """Handle delete users confirmation."""
        if result:
            self.users = [u for u in self.users if u['id'] not in user_ids]
            self.user_store.save_users(self.users)
            self.selected_user_id = None
            self.populate_users_table()
            count = len(user_ids)
            self.show_toast(f"{count} user(s) deleted", "success")

    def copy_full_row(self):
        """Copy selected user row(s) to clipboard."""
        selected = self.users_tree.selectedItems()
        if not selected:
            self.show_toast("Please select a user", "warning")
            return
        
        user_ids = [item.data(0, Qt.UserRole) for item in selected]
        texts = []
        for user_id in user_ids:
            user = next((u for u in self.users if u['id'] == user_id), None)
            if user:
                texts.append(f"Name: {user['full_name']}\nAddress: {user['address']}\nPhone: {user['phone']}\nCountry: {user['country_name']}")
        
        if texts:
            QApplication.clipboard().setText("\n---\n".join(texts))
            count = len(texts)
            self.show_toast(f"{count} row(s) copied!", "success")

    def show_toast(self, message, toast_type="info"):
        """Show a toast notification (replaces existing)."""
        if hasattr(self, '_current_toast') and self._current_toast:
            try:
                self._current_toast.deleteLater()
            except RuntimeError:
                pass
        self._current_toast = Toast(self.window(), message, toast_type)
        self._current_toast.show_at_bottom()


# ============== Main Window ==============

def get_base_path():
    """Get base path for resources (works for both Python and EXE)."""
    if getattr(sys, 'frozen', False):
        # Running as EXE (PyInstaller)
        return os.path.dirname(sys.executable)
    else:
        # Running as Python script
        return os.path.dirname(os.path.abspath(__file__))


class MainWindow(QMainWindow):
    """Main app window with tabs."""
    
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Random Mail & User Generator")
        self.setMinimumSize(960, 720)
        self.setStyleSheet(f"background-color: {Colors.BG};")
        
        # Set window icon (works for both Python and EXE)
        icon_path = os.path.join(get_base_path(), "icon.ico")
        if os.path.exists(icon_path):
            self.setWindowIcon(QIcon(icon_path))

        # Tab Widget
        self.tabs = QTabWidget()
        self.tabs.setStyleSheet(TAB_STYLE)
        self.setCentralWidget(self.tabs)

        # Create tabs
        self.info_tab = InfoTab()
        self.mail_tab = MailTab()
        self.user_tab = UserTab()

        self.tabs.addTab(self.mail_tab, "Mail Dot Generator")
        self.tabs.addTab(self.user_tab, "Random User Generator")
        self.tabs.addTab(self.info_tab, "Info")


# ============== Entry Point ==============

def main():
    app = QApplication(sys.argv)
    
    # Set application-wide font
    from PySide6.QtGui import QFont
    font = QFont("Segoe UI", 9)
    app.setFont(font)
    
    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()