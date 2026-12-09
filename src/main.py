import os
import sys

if sys.platform.startswith("linux"):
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
from src.ui.palette import Palette
from src import resources_rc

app = QApplication(sys.argv)
app.setWindowIcon(QIcon(":/icons/logo.png"))

window = Palette()
window.show()

app.exec()