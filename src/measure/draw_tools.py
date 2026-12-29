from abc import ABC, abstractmethod
from PySide6 import QtCore, QtGui
from src.persistence.settings_manager import SettingsManager

# Both classes method paint uses a blue color for pen
# For now it can stay here, but later should be moved to styles file with other colors
LIGHT_BLUE_COLOR = QtGui.QColor(0, 120, 215)

class SelectionTool(ABC):
    @property
    @abstractmethod
    def type_name(self) -> str:
        """Type getter of selected tool 'Rect', 'Point' etc. for add_data() in data_manager.py."""
        pass

    @abstractmethod
    def on_press(self, pos: QtCore.QPoint) -> None:
        pass

    @abstractmethod
    def on_cancel(self) -> None:
        pass

    @abstractmethod
    def on_move(self, pos: QtCore.QPoint) -> None:
        pass

    @abstractmethod
    def get_results(self, width: int, height: int, dpr: float) -> dict | None:
        """Return dict of data when Enter is pressed, or None if nothing is selected."""
        pass

    @abstractmethod
    def paint(self, painter: QtGui.QPainter, width: int, height: int, dpr: float, draw_label) -> None:
        pass

class BoxSelectionTool(SelectionTool):
    def __init__(self):
        self.rects: list[QtCore.QRect] = []
        self.start_point: QtCore.QPoint | None = None
        self.settings_manager = SettingsManager()

    @property
    def type_name(self) -> str:
        return "Rect"

    def on_press(self, pos: QtCore.QPoint) -> None:
        self.start_point = pos
        self.rects.append(self._create_rect(pos, pos))     

    def on_cancel(self) -> None:
        self.start_point = None
        if self.rects:
            self.rects.pop()

    def on_move(self, pos: QtCore.QPoint) -> None:
        if self.rects:
            self.rects[-1] = self._create_rect(self.start_point, pos) 

    def _create_rect(self, start: QtCore.QPoint, end: QtCore.QPoint) -> QtCore.QRect:
        x1, x2 = sorted((start.x(), end.x()))
        y1, y2 = sorted((start.y(), end.y()))
        return QtCore.QRect(QtCore.QPoint(x1, y1), QtCore.QPoint(x2, y2))

    def get_results(self, width: int, height: int, dpr: float) -> list | None:
        results = []
        screen_origin = self.settings_manager.screen_origin

        for rect in self.rects:
            center = rect.center()

            left_val, top_val = convert_to_screen_origin(rect.left(), rect.top(), width, height, dpr, screen_origin)
            right_val, bottom_val = convert_to_screen_origin(rect.right(), rect.bottom(), width, height, dpr, screen_origin)
            center_x, center_y = convert_to_screen_origin(center.x(), center.y(), width, height, dpr, screen_origin)

            results.append({
                "left": left_val,
                "top": top_val,
                "right": right_val,
                "bottom": bottom_val,
                "center_x": center_x,
                "center_y": center_y,
                "width": abs(right_val - left_val) + 1,
                "height": abs(bottom_val - top_val) + 1,
            })

        return results

    def paint(self, painter: QtGui.QPainter, width: int, height: int, dpr: float, draw_label) -> None:
        blue_pen = QtGui.QPen(LIGHT_BLUE_COLOR, 2)
        screen_origin = self.settings_manager.screen_origin

        for rect in self.rects:    
            center = rect.center()

            left_val, top_val = convert_to_screen_origin(rect.left(), rect.top(), width, height, dpr, screen_origin)
            right_val, bottom_val = convert_to_screen_origin(rect.right(), rect.bottom(), width, height, dpr, screen_origin)

            mid_left = QtCore.QPoint(rect.left(), center.y())
            mid_right = QtCore.QPoint(rect.right(), center.y())
            mid_top = QtCore.QPoint(center.x(), rect.top())
            mid_bottom = QtCore.QPoint(center.x(), rect.bottom())

            painter.setPen(blue_pen)
            painter.setBrush(QtGui.QColor(0, 120, 215, 80))
            painter.drawRect(rect)

            painter.setPen(
                QtGui.QPen(QtGui.QColor("red"), 1, QtCore.Qt.PenStyle.DashLine)
            )
            painter.drawLine(mid_top, QtCore.QPoint(mid_top.x(), 0))
            painter.drawLine(mid_bottom, QtCore.QPoint(mid_bottom.x(), height))
            painter.drawLine(mid_left, QtCore.QPoint(0, mid_left.y()))
            painter.drawLine(mid_right, QtCore.QPoint(width, mid_right.y()))

            painter.setPen(blue_pen)
            painter.setBrush(QtGui.QColor("white"))
            for point in (mid_left, mid_right, mid_top, mid_bottom):
                painter.drawEllipse(point, 4, 4)

            painter.setPen(QtGui.QColor("white"))
            painter.setFont(QtGui.QFont("Arial", 10, QtGui.QFont.Weight.Bold))

            # Clamped physical coordinate labels on all 4 sides
            draw_label(painter, str(top_val), mid_top, "top")
            draw_label(painter, str(bottom_val), mid_bottom, "bottom")
            draw_label(painter, str(left_val), mid_left, "left")
            draw_label(painter, str(right_val), mid_right, "right") 

            
class PointSelectionTool(SelectionTool):
    def __init__(self):
        self.points: list[QtCore.QPoint] = []
        self.settings_manager = SettingsManager()

    @property
    def type_name(self) -> str:
        return "Point"

    def on_press(self, pos: QtCore.QPoint) -> None:
        self.points.append(pos)

    def on_cancel(self) -> None:
        if self.points:
            self.points.pop()

    def on_move(self, pos: QtCore.QPoint) -> None:
        if self.points:
            self.points[-1] = pos  

    def get_results(self, width: int, height: int, dpr: float) -> list | None:
        results = []
        screen_origin = self.settings_manager.screen_origin

        for point in self.points:
            center_x, center_y = convert_to_screen_origin(
                point.x(), point.y(), width, height, dpr, screen_origin
            )
            results.append({
                "center_x": center_x,
                "center_y": center_y,
            })

        return results

    def paint(self, painter: QtGui.QPainter, width: int, height: int, dpr: float, draw_label):
        screen_origin = self.settings_manager.screen_origin

        for point in self.points:
            center_x, center_y = convert_to_screen_origin(
                point.x(), point.y(), width, height, dpr, screen_origin
            )

            painter.setPen(QtGui.QPen(LIGHT_BLUE_COLOR, 2))
            painter.setBrush(QtGui.QColor(0, 120, 215, 80))
            painter.drawEllipse(point, 8, 8)
            painter.setPen(QtGui.QColor("white"))
            painter.setFont(QtGui.QFont("Arial", 10, QtGui.QFont.Weight.Bold))

            draw_label(painter, f"{center_x}, {center_y}", point, "top_right")

def convert_to_screen_origin(
        point_x: int, point_y: int, width: int, height: int, dpr: float, screen_origin: str
    ) -> tuple[int, int]:
        """Outside function to convert Qt coordinates to physical pixels according to configured screen origin from settings."""
        
        raw_point_x = round(point_x * dpr)
        raw_point_y = round(point_y * dpr)
        screen_height = round(height * dpr)
        screen_width = round(width * dpr)

        # Based on screen origin property, invert measurement values
        if screen_origin.startswith("bottomLeft"):
            raw_point_y = screen_height - 1 - raw_point_y
        elif screen_origin.startswith("bottomRight"):
            raw_point_y = screen_height - 1 - raw_point_y
            raw_point_x = screen_width - 1 - raw_point_x
        elif screen_origin.startswith("topRight"):
            raw_point_x = screen_width - 1 - raw_point_x

        # This needs to be improved (adds 1 pixel when a screen origin is selected with offset (1,1))
        if "(1,1)" in screen_origin:
            screen_origin_offset = 1
        else:
            screen_origin_offset = 0

        return raw_point_x + screen_origin_offset, raw_point_y + screen_origin_offset
