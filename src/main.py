import os
import sys

if sys.platform == "linux":
    # For the Linux platform, QT_QPA_PLATFORM needs to be set to xcb
    # so transparent overlays and screen coordinates work on Wayland
    os.environ.setdefault("QT_QPA_PLATFORM", "xcb")
elif sys.platform == "win32":
    # For the Windows platform, set a unique AppUserModelID
    # so Windows shows the app's own icon on the taskbar
    import ctypes
    appid = "Kymelios.Kallimetra.app.1.0"
    ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(appid)

from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QIcon
from src.persistence.data_manager import DataManager
from src.persistence.settings_manager import SettingsManager
from src.ui.palette import Palette
from src import resources_rc

def main():
    app = QApplication(sys.argv)
    app.setWindowIcon(QIcon(":/icons/logo.png"))

    settings = SettingsManager()
    data_manager = DataManager(settings)

    window = Palette(settings, data_manager)
    window.show()

    app.exec()

if __name__ == "__main__":
    main()