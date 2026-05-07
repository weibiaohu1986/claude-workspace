from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QDialog,
    QFormLayout,
    QSpinBox,
    QCheckBox,
    QDialogButtonBox,
    QVBoxLayout,
    QLabel,
)


class SettingsDialog(QDialog):
    def __init__(self, config: dict, parent=None):
        super().__init__(parent)
        self.setWindowTitle("番茄钟设置")
        self.setModal(True)
        self.config = dict(config)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 18, 20, 16)
        layout.setSpacing(12)

        title = QLabel("番茄钟设置")
        title.setObjectName("dialogTitle")
        layout.addWidget(title)

        form = QFormLayout()
        form.setVerticalSpacing(10)
        form.setHorizontalSpacing(16)
        form.setLabelAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)

        self.work_input = self._make_spin(1, 120, int(self.config.get("work_duration", 25)), " 分钟")
        self.short_break_input = self._make_spin(1, 60, int(self.config.get("short_break_duration", 5)), " 分钟")
        self.long_break_input = self._make_spin(1, 120, int(self.config.get("long_break_duration", 15)), " 分钟")
        self.long_break_after = self._make_spin(2, 12, int(self.config.get("long_break_after", 4)), " 个")

        self.auto_start_breaks = QCheckBox("番茄结束后自动开始休息")
        self.auto_start_breaks.setChecked(bool(self.config.get("auto_start_breaks", True)))

        self.auto_start_work = QCheckBox("休息结束后自动开始下一个番茄")
        self.auto_start_work.setChecked(bool(self.config.get("auto_start_work", False)))

        self.sound_enabled = QCheckBox("启用提示音")
        self.sound_enabled.setChecked(bool(self.config.get("sound_enabled", True)))

        self.notification_enabled = QCheckBox("启用桌面通知")
        self.notification_enabled.setChecked(bool(self.config.get("notification_enabled", True)))

        form.addRow("专注时长", self.work_input)
        form.addRow("短休息时长", self.short_break_input)
        form.addRow("长休息时长", self.long_break_input)
        form.addRow("长休息间隔", self.long_break_after)
        form.addRow(self.auto_start_breaks)
        form.addRow(self.auto_start_work)
        form.addRow(self.sound_enabled)
        form.addRow(self.notification_enabled)
        layout.addLayout(form)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.button(QDialogButtonBox.StandardButton.Ok).setText("保存")
        buttons.button(QDialogButtonBox.StandardButton.Cancel).setText("取消")
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

        self.setStyleSheet(
            """
            QDialog {
                background-color: #1e1e2e;
            }
            QLabel {
                color: #cdd6f4;
                font-family: 'Segoe UI', sans-serif;
                font-size: 12px;
            }
            QLabel#dialogTitle {
                color: #f9e2af;
                font-size: 16px;
                font-weight: 600;
                padding-bottom: 4px;
            }
            QSpinBox {
                background-color: #313244;
                color: #cdd6f4;
                border: 1px solid #45475a;
                border-radius: 6px;
                padding: 4px 6px;
                min-width: 110px;
                font-family: 'Segoe UI', sans-serif;
                font-size: 12px;
            }
            QSpinBox::up-button, QSpinBox::down-button {
                background-color: #45475a;
                border: none;
                width: 16px;
            }
            QSpinBox::up-button:hover, QSpinBox::down-button:hover {
                background-color: #585b70;
            }
            QCheckBox {
                color: #cdd6f4;
                font-family: 'Segoe UI', sans-serif;
                font-size: 12px;
                spacing: 8px;
            }
            QCheckBox::indicator {
                width: 16px;
                height: 16px;
                border: 1px solid #585b70;
                border-radius: 4px;
                background-color: #313244;
            }
            QCheckBox::indicator:checked {
                background-color: #FF6B6B;
                border-color: #FF6B6B;
            }
            QPushButton {
                background-color: #45475a;
                color: #cdd6f4;
                border: none;
                border-radius: 6px;
                padding: 6px 16px;
                min-width: 70px;
                font-family: 'Segoe UI', sans-serif;
                font-size: 12px;
            }
            QPushButton:hover {
                background-color: #585b70;
            }
            QPushButton:default {
                background-color: #FF6B6B;
                color: #1e1e2e;
                font-weight: 600;
            }
            QPushButton:default:hover {
                background-color: #ff8585;
            }
            """
        )

    def _make_spin(self, lo: int, hi: int, value: int, suffix: str) -> QSpinBox:
        spin = QSpinBox()
        spin.setRange(lo, hi)
        spin.setSuffix(suffix)
        spin.setValue(value)
        return spin

    def get_config(self) -> dict:
        return {
            "work_duration": self.work_input.value(),
            "short_break_duration": self.short_break_input.value(),
            "long_break_duration": self.long_break_input.value(),
            "long_break_after": self.long_break_after.value(),
            "auto_start_breaks": self.auto_start_breaks.isChecked(),
            "auto_start_work": self.auto_start_work.isChecked(),
            "sound_enabled": self.sound_enabled.isChecked(),
            "notification_enabled": self.notification_enabled.isChecked(),
        }
