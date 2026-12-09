from PySide6.QtWidgets import QWidget, QHBoxLayout, QVBoxLayout, QPushButton, QApplication
from PySide6.QtCore import QSize
from PySide6.QtGui import QIcon, QCloseEvent
from src.measure.draw_pad import DrawPad
from src.measure.draw_tools import BoxSelectionTool, PointSelectionTool, SelectionTool
from src.ui.settings_window import SettingsWindow
from pathlib import Path

ICONS_DIR = Path(__file__).resolve().parent.parent / "icons"

class Palette(QWidget):
    def __init__(self):
        super().__init__()
        self.data = {}

        self.setWindowTitle("Kallimetra")
        self.setFixedHeight(80)
        self.setMinimumWidth(250)
        self.setMaximumWidth(350)

        btn_point = QPushButton()
        btn_point.setIcon(QIcon(str(ICONS_DIR / "point_selection.svg")))
        btn_point.setIconSize(QSize(30, 30))
        btn_point.setFixedSize(56, 56)
        btn_point.setToolTip("Point Selection")
        btn_point.clicked.connect(lambda: self.open_draw_pad(PointSelectionTool()))

        btn_rect = QPushButton()
        btn_rect.setIcon(QIcon(str(ICONS_DIR / "rectangle_selection.svg")))
        btn_rect.setIconSize(QSize(45, 45))
        btn_rect.setFixedSize(56, 56)
        btn_rect.setToolTip("Rectangle Selection")
        btn_rect.clicked.connect(lambda: self.open_draw_pad(BoxSelectionTool()))

        btn_settings = QPushButton("Settings")
        btn_settings.setFixedSize(75, 25)
        btn_settings.clicked.connect(self.open_settings_window)

        btn_exit = QPushButton("Exit")
        btn_exit.setFixedSize(75, 25)
        btn_exit.clicked.connect(QApplication.quit)

        horizontal_layout = QHBoxLayout()
        vertical_layout = QVBoxLayout()

        horizontal_layout.addWidget(btn_point)
        horizontal_layout.addWidget(btn_rect)
        horizontal_layout.addStretch()

        vertical_layout.addWidget(btn_settings)
        vertical_layout.addWidget(btn_exit)
        
        horizontal_layout.addLayout(vertical_layout)
        self.setLayout(horizontal_layout)

    def open_draw_pad(self, tool: SelectionTool):
        self.setWindowOpacity(0)

        self.pad = DrawPad(tool=tool, data=self.data)
        self.pad.closed.connect(self.show)
        self.pad.closed.connect(self._on_draw_pad_close)
        self.pad.showFullScreen()

    def _on_draw_pad_close(self):
        self.pad = None
        self.setWindowOpacity(1)

    def open_settings_window(self):
        self.settings_win = SettingsWindow()
        self.settings_win.show()

    def closeEvent(self, event: QCloseEvent) -> None:
        """When user close palette by clicking native exit button, all other opened winodws will also close"""
        event.accept()
        QApplication.quit()
