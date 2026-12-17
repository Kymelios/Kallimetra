import sys
from PySide6 import QtCore, QtGui, QtWidgets
from PySide6.QtCore import Qt
from src.persistence.json_dumper import add_selected_data_to_json
from src.measure.draw_tools import SelectionTool

class DrawPad(QtWidgets.QWidget):
    closed = QtCore.Signal()

    def __init__(self, tool: SelectionTool, data: dict):
        super().__init__()
        self.tool = tool
        self.data = data

        window_flags = (
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
        )

        if sys.platform.startswith("linux"):
            window_flags |= Qt.WindowType.Popup

        if sys.platform == "win32":
            window_flags |= Qt.WindowType.Tool

        self.setWindowFlags(window_flags)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setGeometry(QtGui.QGuiApplication.primaryScreen().virtualGeometry())
        self.setCursor(Qt.CursorShape.CrossCursor)

    def showEvent(self, event: QtGui.QShowEvent):
        super().showEvent(event)
        self.activateWindow()

    def mousePressEvent(self, event: QtGui.QMouseEvent):
        if event.button() == Qt.MouseButton.LeftButton:
            self.tool.on_press(event.position().toPoint())
            self.update()

    def mouseMoveEvent(self, event: QtGui.QMouseEvent):
        if event.buttons() & Qt.MouseButton.LeftButton:
            self.tool.on_move(event.position().toPoint())
            self.update()

    def keyPressEvent(self, event: QtGui.QKeyEvent):
        """Handle keyboard input during tool selection and verify whether selection data was entered."""
        if event.key() == Qt.Key.Key_Escape:
            self.close()
        elif event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
            selection_data = self.tool.get_result(
                self.width(), self.height(), self.devicePixelRatioF()
            )
            if selection_data is not None:
                add_selected_data_to_json(self.data, self.tool.type_name, selection_data)
            self.close()

    def closeEvent(self, event: QtGui.QCloseEvent):
        self.closed.emit()
        super().closeEvent(event)

    def paintEvent(self, event: QtGui.QPaintEvent):
        painter = QtGui.QPainter(self)
        painter.setRenderHint(QtGui.QPainter.RenderHint.Antialiasing)
        painter.fillRect(self.rect(), QtGui.QColor(0, 0, 0, 100))

        # This delegates all shape and label drawing to whichever tool is active
        self.tool.paint(painter, self.width(), self.height(), self.devicePixelRatioF(), self._draw_label)

    def _draw_label(
            self,
            painter: QtGui.QPainter,
            text: str,
            anchor: QtCore.QPoint,
            side: str,
            offset: int = 8,
            margin: int = 6,
        ):
            """This function is responsible for placement of coordinates during measuring.

            1. painter: QPainter instance used to render the coordinate text and background box on the overlay.
            2. text: Formatted coordinate string to display inside the label.
            3. anchor: Reference screen point that the label attaches to.
            4. side: Label placement relative to anchor: top, bottom, left, right, top_right, etc. 
            5. offset: Adjusts placement of label.
            6. margin: Creates a space, so text never touches the very border of monitor.
            """
            
            # Getting exact pixel size of the string with a small padding
            label_rect = painter.fontMetrics().boundingRect(text).adjusted(-4, -4, 4, 4)
            label_rect.moveCenter(anchor)

            if side == "top":
                label_rect.moveBottom(anchor.y() - offset)
            elif side == "bottom":
                label_rect.moveTop(anchor.y() + offset)
            elif side == "left":
                label_rect.moveRight(anchor.x() - offset)
            elif side == "right":
                label_rect.moveLeft(anchor.x() + offset)
            elif side == "top_right":
                label_rect.moveBottomLeft(QtCore.QPoint(anchor.x() + offset, anchor.y() - offset))    

            # Clamping label position to keep text inside screen bounds without losing box size
            clamped_x = max(margin, min(label_rect.x(), self.width() - label_rect.width() - margin))
            clamped_y = max(margin, min(label_rect.y(), self.height() - label_rect.height() - margin))
            label_rect.moveTopLeft(QtCore.QPoint(clamped_x, clamped_y))

            painter.drawText(label_rect, Qt.AlignmentFlag.AlignCenter, text)
