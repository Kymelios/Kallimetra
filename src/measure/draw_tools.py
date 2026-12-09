from abc import ABC, abstractmethod
from PySide6 import QtCore, QtGui
from src.persistence.settings_manager import SettingsManager
from typing import TYPE_CHECKING

# This check used due to circular import error with DrawPad class (temporary solution)
if TYPE_CHECKING: 
    from src.measure.draw_pad import DrawPad

class SelectionTool(ABC):
    @property
    @abstractmethod
    def type_name(self) -> str:
        """Type getter of selected tool 'Rect' or 'Point' for add_selected_data_to_json() in json_dumper.py."""
        pass

    @abstractmethod
    def on_press(self, pos: QtCore.QPoint) -> None:
        pass

    @abstractmethod
    def on_move(self, pos: QtCore.QPoint) -> None:
        pass

    @abstractmethod
    def get_result(self, pad: "DrawPad") -> dict | None:
        """Return dict of data when Enter is pressed, or None if nothing is selected."""
        pass

    @abstractmethod
    def paint(self, pad: "DrawPad", painter: QtGui.QPainter) -> None:
        pass

# Both classes method paint uses a blue color for pen
# For now it can stay here, but later should be moved to styles file with other colors
LIGHT_BLUE_COLOR = QtGui.QColor(0, 120, 215)

class BoxSelectionTool(SelectionTool):
    def __init__(self):
        self.start_point: QtCore.QPoint | None = None
        self.current_point: QtCore.QPoint | None = None
        self.settings_manager = SettingsManager()

    @property
    def type_name(self) -> str:
        return "Rect"

    def on_press(self, pos: QtCore.QPoint) -> None:
        self.start_point = pos
        self.current_point = pos

    def on_move(self, pos: QtCore.QPoint) -> None:
        self.current_point = pos

    def get_result(self, pad: "DrawPad") -> dict | None:
        if self.start_point is None or self.current_point is None:
            return None

        # This ensures that top-left and bottom-right corners are ordered regardless of drag direction
        x1, x2 = sorted((self.start_point.x(), self.current_point.x()))
        y1, y2 = sorted((self.start_point.y(), self.current_point.y()))
        rect = QtCore.QRect(QtCore.QPoint(x1, y1), QtCore.QPoint(x2, y2))
        center = rect.center()

        dpr = pad.devicePixelRatioF()
        screen_height = round(pad.height() * dpr)
        screen_origin = self.settings_manager.get_screen_origin

        left_val, top_val = convert_to_screen_origin(rect.left(), rect.top(), screen_height, dpr, screen_origin)
        right_val, bottom_val = convert_to_screen_origin(rect.right(), rect.bottom(), screen_height, dpr, screen_origin)
        center_x, center_y = convert_to_screen_origin(center.x(), center.y(), screen_height, dpr, screen_origin)

        return {
            "left": left_val,
            "top": top_val,
            "right": right_val,
            "bottom": bottom_val,
            "center_x": center_x,
            "center_y": center_y,
            "width": abs(right_val - left_val) + 1,
            "height": abs(bottom_val - top_val) + 1,
        }

    def paint(self, pad: "DrawPad", painter: QtGui.QPainter) -> None:
        metrics = self.get_result(pad)
        if metrics is None:
            return

        x1, x2 = sorted((self.start_point.x(), self.current_point.x()))
        y1, y2 = sorted((self.start_point.y(), self.current_point.y()))
        rect = QtCore.QRect(QtCore.QPoint(x1, y1), QtCore.QPoint(x2, y2))
        center = rect.center()

        mid_left = QtCore.QPoint(rect.left(), center.y())
        mid_right = QtCore.QPoint(rect.right(), center.y())
        mid_top = QtCore.QPoint(center.x(), rect.top())
        mid_bottom = QtCore.QPoint(center.x(), rect.bottom())

        # Selection Rect
        blue_pen = QtGui.QPen(LIGHT_BLUE_COLOR, 2)
        painter.setPen(blue_pen)
        painter.setBrush(QtGui.QColor(0, 120, 215, 80))
        painter.drawRect(rect)

        painter.setPen(
            QtGui.QPen(QtGui.QColor("red"), 1, QtCore.Qt.PenStyle.DashLine)
        )
        painter.drawLine(mid_top, QtCore.QPoint(mid_top.x(), 0))
        painter.drawLine(mid_bottom, QtCore.QPoint(mid_bottom.x(), pad.height()))
        painter.drawLine(mid_left, QtCore.QPoint(0, mid_left.y()))
        painter.drawLine(mid_right, QtCore.QPoint(pad.width(), mid_right.y()))

        painter.setPen(blue_pen)
        painter.setBrush(QtGui.QColor("white"))
        for point in (mid_left, mid_right, mid_top, mid_bottom):
            painter.drawEllipse(point, 4, 4)

        # Clamped physical coordinate labels on all 4 sides
        painter.setPen(QtGui.QColor("white"))
        painter.setFont(QtGui.QFont("Arial", 10, QtGui.QFont.Weight.Bold))

        pad._draw_label(painter, str(metrics["top"]), mid_top, "top")
        pad._draw_label(painter, str(metrics["bottom"]), mid_bottom, "bottom")
        pad._draw_label(painter, str(metrics["left"]), mid_left, "left")
        pad._draw_label(painter, str(metrics["right"]), mid_right, "right")

class PointSelectionTool(SelectionTool):
    def __init__(self):
        self.start_point: QtCore.QPoint | None = None
        self.settings_manager = SettingsManager()

    @property
    def type_name(self) -> str:
        return "Point"

    def on_press(self, pos: QtCore.QPoint) -> None:
        self.start_point = pos

    def on_move(self, pos: QtCore.QPoint) -> None:
        self.start_point = pos

    def get_result(self, pad: "DrawPad") -> dict | None:
        if self.start_point is None:
            return None
        dpr = pad.devicePixelRatioF()
        screen_origin = self.settings_manager.get_screen_origin

        screen_height = round(pad.height() * dpr)
        center_x, center_y = convert_to_screen_origin(self.start_point.x(), self.start_point.y(), screen_height, dpr, screen_origin)

        return {
            "center_x": center_x,
            "center_y": center_y,
        }

    def paint(self, pad: "DrawPad", painter: QtGui.QPainter) -> None:
        point_metrics = self.get_result(pad)
        if point_metrics is None:
            return
        
        if self.start_point is None:
            return

        point_pos = QtCore.QPoint(self.start_point.x(), self.start_point.y())

        blue_pen = QtGui.QPen(LIGHT_BLUE_COLOR, 2)
        painter.setPen(blue_pen)
        painter.setBrush(QtGui.QColor(0, 120, 215, 80))
        painter.drawEllipse(point_pos, 8, 8)

        painter.setPen(QtGui.QColor("white"))
        painter.setFont(QtGui.QFont("Arial", 10, QtGui.QFont.Weight.Bold))

        selected_point_center = f"{point_metrics['center_x']}, {point_metrics['center_y']}"
        pad._draw_label(painter, selected_point_center, point_pos, "top_right")

def convert_to_screen_origin(
        point_x: int, point_y: int, screen_height: int, dpr: float, screen_origin: str
    ) -> tuple[int, int]:
        """Outside function to convert Qt coordinates to physical pixels according to configured screen origin from settings."""
        
        raw_point_x = round(point_x * dpr)
        raw_point_y = round(point_y * dpr)

        # If we start with bottomLeft we should invert the height
        if screen_origin.startswith("bottomLeft"):
            raw_point_y = screen_height - 1 - raw_point_y

        # This needs to be improved (adds 1 pixel when a start poing is (1,1))
        if "(1,1)" in screen_origin:
            screen_origin_offset = 1
        else:
            screen_origin_offset = 0

        return raw_point_x + screen_origin_offset, raw_point_y + screen_origin_offset
