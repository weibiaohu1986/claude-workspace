import sys

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QIcon, QPixmap, QPainter, QColor


def play_notification_sound():
    try:
        if sys.platform == "win32":
            import winsound
            winsound.MessageBeep(winsound.MB_ICONASTERISK)
        else:
            from PyQt6.QtWidgets import QApplication
            QApplication.beep()
    except Exception:
        pass


def create_app_icon() -> QIcon:
    sizes = [16, 24, 32, 48, 64, 128, 256]
    icon = QIcon()
    for size in sizes:
        pixmap = QPixmap(size, size)
        pixmap.fill(Qt.GlobalColor.transparent)
        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setPen(Qt.PenStyle.NoPen)

        body_offset_y = size // 5
        body_diameter = size - size // 8
        body_x = (size - body_diameter) // 2
        painter.setBrush(QColor("#FF6B6B"))
        painter.drawEllipse(body_x, body_offset_y, body_diameter, size - body_offset_y - size // 16)

        painter.setBrush(QColor("#ff5252"))
        highlight_w = body_diameter // 3
        highlight_h = body_diameter // 4
        painter.drawEllipse(
            body_x + body_diameter - highlight_w - size // 10,
            body_offset_y + size // 12,
            highlight_w,
            highlight_h,
        )

        painter.setBrush(QColor("#43a047"))
        leaf_w = size // 2
        leaf_h = max(3, size // 5)
        painter.drawEllipse((size - leaf_w) // 2, max(0, body_offset_y - leaf_h // 2), leaf_w, leaf_h)

        painter.setBrush(QColor("#2e7d32"))
        stem_w = max(2, size // 16)
        stem_h = max(2, size // 10)
        painter.drawRect(
            (size - stem_w) // 2,
            max(0, body_offset_y - leaf_h // 2 - stem_h + 1),
            stem_w,
            stem_h,
        )
        painter.end()
        icon.addPixmap(pixmap)
    return icon
