import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from PyQt6.QtWidgets import QApplication, QMessageBox, QSystemTrayIcon

from config_manager import load_config
from main_window import MainWindow
from utils import create_app_icon


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("Pomodoro")
    app.setQuitOnLastWindowClosed(False)
    app.setWindowIcon(create_app_icon())

    if not QSystemTrayIcon.isSystemTrayAvailable():
        QMessageBox.critical(None, "番茄钟", "当前系统不支持系统托盘，无法启动。")
        sys.exit(1)

    config = load_config()
    window = MainWindow(config)
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
