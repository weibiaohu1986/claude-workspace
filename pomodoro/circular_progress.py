from PyQt6.QtCore import Qt, QRectF
from PyQt6.QtGui import QPainter, QPen, QColor, QFont
from PyQt6.QtWidgets import QWidget


class CircularProgressBar(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._progress = 0.0
        self._text = "25:00"
        self._subtitle = ""
        self._color = QColor("#FF6B6B")
        self._bg_color = QColor("#3a3a4a")
        self._pen_width = 12
        self.setMinimumSize(220, 220)

    def set_progress(self, value: float):
        self._progress = max(0.0, min(1.0, value))
        self.update()

    def set_text(self, text: str):
        self._text = text
        self.update()

    def set_subtitle(self, text: str):
        self._subtitle = text
        self.update()

    def set_color(self, color):
        self._color = QColor(color)
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        side = min(self.width(), self.height())
        margin = self._pen_width + 4
        rect = QRectF(
            (self.width() - side) / 2 + margin,
            (self.height() - side) / 2 + margin,
            side - 2 * margin,
            side - 2 * margin,
        )

        pen_bg = QPen(self._bg_color, self._pen_width)
        pen_bg.setCapStyle(Qt.PenCapStyle.RoundCap)
        painter.setPen(pen_bg)
        painter.drawArc(rect, 0, 360 * 16)

        pen_fg = QPen(self._color, self._pen_width)
        pen_fg.setCapStyle(Qt.PenCapStyle.RoundCap)
        painter.setPen(pen_fg)
        span_angle = -int(self._progress * 360 * 16)
        painter.drawArc(rect, 90 * 16, span_angle)

        painter.setPen(QColor("#FFFFFF"))
        font = QFont()
        font.setFamily("Segoe UI")
        font.setPointSize(max(28, int(side * 0.18)))
        font.setWeight(QFont.Weight.Light)
        painter.setFont(font)
        painter.drawText(rect, Qt.AlignmentFlag.AlignCenter, self._text)

        if self._subtitle:
            painter.setPen(QColor("#a6adc8"))
            sub_font = QFont()
            sub_font.setFamily("Segoe UI")
            sub_font.setPointSize(11)
            painter.setFont(sub_font)
            sub_rect = QRectF(rect)
            sub_rect.translate(0, max(35, int(side * 0.17)))
            painter.drawText(sub_rect, Qt.AlignmentFlag.AlignCenter, self._subtitle)
