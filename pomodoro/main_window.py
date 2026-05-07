from PyQt6.QtCore import Qt
from PyQt6.QtGui import QAction
from PyQt6.QtWidgets import (
    QApplication,
    QHBoxLayout,
    QLabel,
    QMenu,
    QPushButton,
    QSizePolicy,
    QSystemTrayIcon,
    QVBoxLayout,
    QWidget,
)

from circular_progress import CircularProgressBar
from config_manager import save_config
from settings_dialog import SettingsDialog
from timer_logic import PomodoroTimer, TimerMode, TimerState
from utils import create_app_icon, play_notification_sound


MODE_COLORS = {
    TimerMode.WORK: "#FF6B6B",
    TimerMode.SHORT_BREAK: "#4ECDC4",
    TimerMode.LONG_BREAK: "#45B7D1",
}

MODE_LABELS = {
    TimerMode.WORK: "专注",
    TimerMode.SHORT_BREAK: "短休息",
    TimerMode.LONG_BREAK: "长休息",
}


class MainWindow(QWidget):
    def __init__(self, config: dict):
        super().__init__()
        self.config = config
        self.timer_logic = PomodoroTimer(config, self)
        self._drag_pos = None

        self.setWindowTitle("番茄钟")
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.Window)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        if config.get("always_on_top", False):
            self.setWindowFlag(Qt.WindowType.WindowStaysOnTopHint, True)
        self.setWindowIcon(create_app_icon())
        self.resize(360, 480)

        self._build_ui()
        self._setup_tray()
        self._connect_signals()

        self._on_mode_changed(self.timer_logic.mode)
        self._on_state_changed(self.timer_logic.state)
        self._update_display()

    def _build_ui(self):
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)

        self.container = QWidget(self)
        self.container.setObjectName("container")
        outer.addWidget(self.container)

        layout = QVBoxLayout(self.container)
        layout.setContentsMargins(20, 14, 20, 18)
        layout.setSpacing(12)

        # 顶栏
        top_bar = QHBoxLayout()
        top_bar.setSpacing(4)
        self.title_label = QLabel("🍅 番茄钟")
        self.title_label.setObjectName("titleLabel")

        self.pin_button = self._make_top_button("📌", "窗口置顶", checkable=True)
        self.pin_button.setChecked(self.config.get("always_on_top", False))
        self.settings_button = self._make_top_button("⚙", "设置")
        self.minimize_button = self._make_top_button("─", "最小化到托盘")
        self.close_button = self._make_top_button("×", "退出", object_name="closeButton")

        top_bar.addWidget(self.title_label)
        top_bar.addStretch()
        top_bar.addWidget(self.pin_button)
        top_bar.addWidget(self.settings_button)
        top_bar.addWidget(self.minimize_button)
        top_bar.addWidget(self.close_button)
        layout.addLayout(top_bar)

        # 模式切换
        modes_layout = QHBoxLayout()
        modes_layout.setSpacing(6)
        self.mode_buttons = {}
        for mode in (TimerMode.WORK, TimerMode.SHORT_BREAK, TimerMode.LONG_BREAK):
            btn = QPushButton(MODE_LABELS[mode])
            btn.setObjectName("modeButton")
            btn.setCheckable(True)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            modes_layout.addWidget(btn)
            self.mode_buttons[mode] = btn
        layout.addLayout(modes_layout)

        # 圆形进度条
        self.progress = CircularProgressBar()
        self.progress.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        layout.addWidget(self.progress, stretch=1)

        # 控制按钮
        controls = QHBoxLayout()
        controls.setSpacing(10)

        self.reset_button = QPushButton("重置")
        self.reset_button.setObjectName("secondaryButton")
        self.reset_button.setCursor(Qt.CursorShape.PointingHandCursor)

        self.action_button = QPushButton("开始")
        self.action_button.setObjectName("primaryButton")
        self.action_button.setCursor(Qt.CursorShape.PointingHandCursor)

        self.skip_button = QPushButton("跳过")
        self.skip_button.setObjectName("secondaryButton")
        self.skip_button.setCursor(Qt.CursorShape.PointingHandCursor)

        controls.addWidget(self.reset_button)
        controls.addWidget(self.action_button, stretch=2)
        controls.addWidget(self.skip_button)
        layout.addLayout(controls)

        # 底部统计
        self.stats_label = QLabel("已完成 0 个番茄")
        self.stats_label.setObjectName("statsLabel")
        self.stats_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.stats_label)

    def _make_top_button(self, text: str, tooltip: str, checkable: bool = False, object_name: str = "topButton") -> QPushButton:
        btn = QPushButton(text)
        btn.setObjectName(object_name)
        btn.setToolTip(tooltip)
        btn.setFixedSize(28, 28)
        btn.setCursor(Qt.CursorShape.PointingHandCursor)
        if checkable:
            btn.setCheckable(True)
        return btn

    def _apply_stylesheet(self):
        color = MODE_COLORS[self.timer_logic.mode]
        self.setStyleSheet(
            f"""
            QWidget#container {{
                background-color: #1e1e2e;
                border-radius: 18px;
                border: 1px solid #2d2d3f;
            }}
            QLabel#titleLabel {{
                color: #cdd6f4;
                font-family: 'Segoe UI', sans-serif;
                font-size: 14px;
                font-weight: 600;
                padding-left: 4px;
            }}
            QLabel#statsLabel {{
                color: #a6adc8;
                font-family: 'Segoe UI', sans-serif;
                font-size: 12px;
            }}
            QPushButton#topButton {{
                background-color: transparent;
                color: #a6adc8;
                border: none;
                border-radius: 6px;
                font-size: 14px;
            }}
            QPushButton#topButton:hover {{
                background-color: #313244;
                color: #cdd6f4;
            }}
            QPushButton#topButton:checked {{
                background-color: #45475a;
                color: #f9e2af;
            }}
            QPushButton#closeButton {{
                background-color: transparent;
                color: #a6adc8;
                border: none;
                border-radius: 6px;
                font-size: 18px;
                font-weight: 500;
            }}
            QPushButton#closeButton:hover {{
                background-color: #f38ba8;
                color: #1e1e2e;
            }}
            QPushButton#modeButton {{
                background-color: #313244;
                color: #a6adc8;
                border: none;
                border-radius: 8px;
                padding: 6px 8px;
                font-family: 'Segoe UI', sans-serif;
                font-size: 12px;
                font-weight: 500;
            }}
            QPushButton#modeButton:hover {{
                background-color: #45475a;
                color: #cdd6f4;
            }}
            QPushButton#modeButton:checked {{
                background-color: {color};
                color: #1e1e2e;
                font-weight: 600;
            }}
            QPushButton#primaryButton {{
                background-color: {color};
                color: #1e1e2e;
                border: none;
                border-radius: 12px;
                padding: 12px 20px;
                font-family: 'Segoe UI', sans-serif;
                font-size: 14px;
                font-weight: 600;
            }}
            QPushButton#primaryButton:hover {{
                background-color: #ffffff;
            }}
            QPushButton#primaryButton:pressed {{
                background-color: #e0e0e0;
            }}
            QPushButton#secondaryButton {{
                background-color: #313244;
                color: #cdd6f4;
                border: none;
                border-radius: 12px;
                padding: 12px 14px;
                font-family: 'Segoe UI', sans-serif;
                font-size: 13px;
            }}
            QPushButton#secondaryButton:hover {{
                background-color: #45475a;
            }}
            """
        )

    def _setup_tray(self):
        self.tray_icon = QSystemTrayIcon(self)
        self.tray_icon.setIcon(create_app_icon())
        self.tray_icon.setToolTip("番茄钟")

        menu = QMenu()
        show_action = QAction("显示窗口", self)
        show_action.triggered.connect(self.show_from_tray)
        menu.addAction(show_action)

        self.tray_action_action = QAction("开始", self)
        self.tray_action_action.triggered.connect(self._on_action_clicked)
        menu.addAction(self.tray_action_action)

        reset_action = QAction("重置当前", self)
        reset_action.triggered.connect(self.timer_logic.reset)
        menu.addAction(reset_action)

        skip_action = QAction("跳过当前", self)
        skip_action.triggered.connect(self.timer_logic.skip)
        menu.addAction(skip_action)

        menu.addSeparator()
        quit_action = QAction("退出番茄钟", self)
        quit_action.triggered.connect(QApplication.instance().quit)
        menu.addAction(quit_action)

        self.tray_icon.setContextMenu(menu)
        self.tray_icon.activated.connect(self._on_tray_activated)
        self.tray_icon.show()

    def _on_tray_activated(self, reason):
        if reason in (
            QSystemTrayIcon.ActivationReason.Trigger,
            QSystemTrayIcon.ActivationReason.DoubleClick,
        ):
            if self.isVisible():
                self.hide()
            else:
                self.show_from_tray()

    def show_from_tray(self):
        self.show()
        self.raise_()
        self.activateWindow()

    def _connect_signals(self):
        self.timer_logic.tick.connect(self._on_tick)
        self.timer_logic.state_changed.connect(self._on_state_changed)
        self.timer_logic.mode_changed.connect(self._on_mode_changed)
        self.timer_logic.completed.connect(self._on_session_completed)

        self.action_button.clicked.connect(self._on_action_clicked)
        self.reset_button.clicked.connect(self.timer_logic.reset)
        self.skip_button.clicked.connect(self.timer_logic.skip)

        self.pin_button.toggled.connect(self._on_pin_toggled)
        self.settings_button.clicked.connect(self._open_settings)
        self.minimize_button.clicked.connect(self.hide)
        self.close_button.clicked.connect(QApplication.instance().quit)

        for mode, btn in self.mode_buttons.items():
            btn.clicked.connect(lambda _checked, m=mode: self._switch_mode(m))

    def _switch_mode(self, mode: TimerMode):
        self.timer_logic.set_mode(mode)

    def _on_action_clicked(self):
        if self.timer_logic.state == TimerState.RUNNING:
            self.timer_logic.pause()
        else:
            self.timer_logic.start()

    def _on_tick(self, _remaining: int):
        self._update_display()

    def _on_state_changed(self, state):
        if state == TimerState.RUNNING:
            self.action_button.setText("暂停")
            self.tray_action_action.setText("暂停")
        elif state == TimerState.PAUSED:
            self.action_button.setText("继续")
            self.tray_action_action.setText("继续")
        else:
            self.action_button.setText("开始")
            self.tray_action_action.setText("开始")
        self._update_tray_tooltip()

    def _on_mode_changed(self, mode):
        for m, btn in self.mode_buttons.items():
            btn.setChecked(m == mode)
        self._apply_stylesheet()
        self.progress.set_color(MODE_COLORS[mode])
        self._update_display()

    def _on_session_completed(self, finished_mode):
        if self.config.get("sound_enabled", True):
            play_notification_sound()
        if self.config.get("notification_enabled", True):
            if finished_mode == TimerMode.WORK:
                title = "🍅 番茄完成！"
                msg = f"恭喜完成一个番茄钟，已累计 {self.timer_logic.completed_pomodoros} 个，现在去休息一下吧。"
            elif finished_mode == TimerMode.SHORT_BREAK:
                title = "短休息结束"
                msg = "回到工作中，继续保持专注！"
            else:
                title = "长休息结束"
                msg = "充足的休息后，开启新一轮专注！"
            self.tray_icon.showMessage(title, msg, QSystemTrayIcon.MessageIcon.Information, 5000)
        self.stats_label.setText(f"已完成 {self.timer_logic.completed_pomodoros} 个番茄")

    def _update_display(self):
        remaining = self.timer_logic.remaining_seconds()
        total = self.timer_logic.total_seconds()
        progress = 1.0 - (remaining / total if total > 0 else 0)
        minutes = remaining // 60
        seconds = remaining % 60
        self.progress.set_text(f"{minutes:02d}:{seconds:02d}")
        self.progress.set_subtitle(MODE_LABELS[self.timer_logic.mode])
        self.progress.set_progress(progress)
        self._update_tray_tooltip()

    def _update_tray_tooltip(self):
        remaining = self.timer_logic.remaining_seconds()
        minutes = remaining // 60
        seconds = remaining % 60
        mode_label = MODE_LABELS[self.timer_logic.mode]
        suffix = ""
        if self.timer_logic.state == TimerState.PAUSED:
            suffix = "（已暂停）"
        elif self.timer_logic.state == TimerState.IDLE:
            suffix = "（待开始）"
        self.tray_icon.setToolTip(f"番茄钟 · {mode_label} {minutes:02d}:{seconds:02d}{suffix}")

    def _on_pin_toggled(self, checked: bool):
        self.config["always_on_top"] = checked
        save_config(self.config)
        self.setWindowFlag(Qt.WindowType.WindowStaysOnTopHint, checked)
        self.show()

    def _open_settings(self):
        dialog = SettingsDialog(self.config, self)
        if dialog.exec():
            new_values = dialog.get_config()
            self.config.update(new_values)
            save_config(self.config)
            self.timer_logic.update_config(self.config)
            self._update_display()

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self._drag_pos = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            event.accept()

    def mouseMoveEvent(self, event):
        if event.buttons() == Qt.MouseButton.LeftButton and self._drag_pos is not None:
            self.move(event.globalPosition().toPoint() - self._drag_pos)
            event.accept()

    def mouseReleaseEvent(self, event):
        self._drag_pos = None
        event.accept()

    def closeEvent(self, event):
        self.tray_icon.hide()
        event.accept()
