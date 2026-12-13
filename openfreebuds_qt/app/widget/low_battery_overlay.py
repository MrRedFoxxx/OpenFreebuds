from PyQt6.QtCore import QEasingCurve, QPoint, QPointF, QPropertyAnimation, QRectF, Qt, QTimer
from PyQt6.QtGui import (QColor, QFont, QGuiApplication, QPainter, QPainterPath,
                         QPen, QPixmap)
from PyQt6.QtWidgets import QFrame, QHBoxLayout, QLabel, QVBoxLayout, QWidget

from openfreebuds_qt.utils import get_img_colored


class _IslandFrame(QFrame):
    """
    Dynamic Island shape, copied from the designer mock-up (660x80):

    - black body from x=80 to x=580, rounded bottom corners;
    - top "wings" reaching towards the screen corners;
    - the two white circles of the mock-up are the rounded corners of the
      display, so they are cut out (transparent), not painted.

    The designer file is `Group 75.svg`, path data is used verbatim.
    """

    DESIGN_WIDTH = 660
    DESIGN_HEIGHT = 80

    def paintEvent(self, event):
        del event
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        scale_x = self.width() / self.DESIGN_WIDTH
        scale_y = self.height() / self.DESIGN_HEIGHT

        path = QPainterPath()
        path.moveTo(80 * scale_x, 0.0)
        path.lineTo(580 * scale_x, 0.0)
        path.lineTo(580 * scale_x, 48 * scale_y)
        path.cubicTo(580 * scale_x, 65.6731 * scale_y,
                     565.673 * scale_x, 80 * scale_y,
                     548 * scale_x, 80 * scale_y)
        path.lineTo(120 * scale_x, 80 * scale_y)
        path.cubicTo(97.9086 * scale_x, 80 * scale_y,
                     80 * scale_x, 62.0914 * scale_y,
                     80 * scale_x, 40 * scale_y)
        path.closeSubpath()

        # wings that connect the body to the screen corners. They overlap the
        # body, so the path must use the winding rule - the default odd-even
        # rule would punch the overlapping area out and leave white squares.
        path.setFillRule(Qt.FillRule.WindingFill)
        path.addRect(QRectF(40 * scale_x, 0, 80 * scale_x, 40 * scale_y))
        path.addRect(QRectF(540 * scale_x, 0, 80 * scale_x, 40 * scale_y))

        # screen corner cut-outs: white circles in the mock-up = transparency
        cuts = QPainterPath()
        cuts.setFillRule(Qt.FillRule.WindingFill)
        cuts.addEllipse(QRectF(0, 0, 80 * scale_x, 80 * scale_y))
        cuts.addEllipse(QRectF(580 * scale_x, 0, 80 * scale_x, 80 * scale_y))

        shape = path.subtracted(cuts)
        shape.setFillRule(Qt.FillRule.WindingFill)
        painter.fillPath(shape, QColor(0, 0, 0))
        painter.end()


class _RingItem(QWidget):
    """
    HUAWEI-style circular battery gauge: progress ring, device glyph inside and
    the percentage under it. Mirrors the badges from the phone app's battery
    widget, packed horizontally for the Dynamic Island.
    """

    RING_DIAMETER = 26
    RING_WIDTH = 3.0
    WIDGET_WIDTH = 36
    WIDGET_HEIGHT = 42
    TEXT_HEIGHT = 12

    TRACK = QColor(58, 58, 62)
    NORMAL = QColor(143, 196, 106)
    LOW = QColor(232, 131, 74)
    GLYPH = QColor(232, 232, 238)
    TEXT = QColor(198, 198, 208)

    def __init__(self, kind: str, level: int, parent=None):
        super().__init__(parent)
        self._kind = kind
        self._level = max(0, min(100, int(level)))
        self.setFixedSize(self.WIDGET_WIDTH, self.WIDGET_HEIGHT)

    def paintEvent(self, event):
        del event
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        diameter = self.RING_DIAMETER
        left = (self.width() - diameter) / 2
        # the pen is centred on the path, so keep half of its width away from
        # the widget edge, otherwise the top of the ring gets clipped
        top = self.RING_WIDTH / 2 + 1.0
        rect = QRectF(left, top, diameter, diameter)

        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(QPen(self.TRACK, self.RING_WIDTH))
        painter.drawEllipse(rect)

        color = self.LOW if self._level <= 20 else self.NORMAL
        pen = QPen(color, self.RING_WIDTH)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        painter.setPen(pen)
        span = int(-360 * 16 * self._level / 100)
        painter.drawArc(rect, 90 * 16, span)

        self._draw_glyph(painter, rect.center(), color)
        self._draw_text(painter)

    def _draw_glyph(self, painter: QPainter, center, color: QColor):
        del color
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(self.GLYPH)
        x, y = center.x(), center.y()

        if self._kind == "headphones":
            # over-ear headphones: headband arc and two ear cups
            pen = QPen(self.GLYPH, 1.8)
            pen.setCapStyle(Qt.PenCapStyle.RoundCap)
            painter.setPen(pen)
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawArc(QRectF(x - 6.6, y - 7.2, 13.2, 13.2), 20 * 16, 140 * 16)
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(self.GLYPH)
            painter.drawRoundedRect(QRectF(x - 8.2, y - 1.4, 3.8, 6.8), 1.7, 1.7)
            painter.drawRoundedRect(QRectF(x + 4.4, y - 1.4, 3.8, 6.8), 1.7, 1.7)
            return

        if self._kind == "neckband":
            # neckband seen from the front: the band arcs over the top and the
            # two earbuds hang from its ends. An arc below the buds would read
            # like a smiley face at this size.
            pen = QPen(self.GLYPH, 1.6)
            pen.setCapStyle(Qt.PenCapStyle.RoundCap)
            painter.setPen(pen)
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawArc(QRectF(x - 6.4, y - 6.6, 12.8, 11.0), 20 * 16, 140 * 16)

            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(self.GLYPH)
            for side in (-1.0, 1.0):
                bx = x + side * 6.0
                by = y + 2.6
                painter.drawEllipse(QRectF(bx - 1.9, by - 1.9, 3.8, 3.8))
                painter.drawRoundedRect(QRectF(bx - 1.0, by + 0.6, 2.0, 3.2), 1.0, 1.0)
            return

        if self._kind == "case":
            # closed charging case with a lid seam
            body = QRectF(x - 6.4, y - 4.4, 12.8, 8.8)
            painter.drawRoundedRect(body, 2.6, 2.6)
            painter.setPen(QPen(QColor(26, 26, 28), 0.9))
            painter.drawLine(QPointF(x - 5.2, y - 1.0), QPointF(x + 5.2, y - 1.0))
            return

        # earbud: round speaker bulb plus a stem, mirrored per side
        mirror = -1.0 if self._kind == "left" else 1.0
        bulb = QRectF(x - 3.7 - mirror * 0.8, y - 4.7, 6.6, 6.6)
        painter.drawEllipse(bulb)
        stem = QRectF(x + mirror * 0.5 - 1.5, y - 0.6, 3.0, 6.4)
        painter.drawRoundedRect(stem, 1.5, 1.5)

    def _draw_text(self, painter: QPainter):
        font = QFont("Segoe UI")
        font.setPixelSize(11)
        font.setWeight(QFont.Weight.Bold)
        painter.setFont(font)
        painter.setPen(self.TEXT)
        ring_diameter = self.RING_DIAMETER
        text_top = self.RING_WIDTH / 2 + 1.0 + ring_diameter + 1.5
        painter.drawText(QRectF(0, text_top, self.width(), self.TEXT_HEIGHT),
                         Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignTop,
                         f"{self._level}%")


class LowBatteryOverlay(QWidget):
    DISPLAY_MS = 3000
    SHOW_DURATION_MS = 230
    HIDE_DURATION_MS = 180
    SLIDE_OFFSET = 22
    TOP_MARGIN = 18
    ICON_COLOR = (244, 246, 248, 255)
    VALUE_COLOR_DEFAULT = "#f4f6f8"
    VALUE_COLOR_WARNING = "#ffb454"
    VALUE_COLOR_CRITICAL = "#ff5f57"
    ISLAND_WIDTH = 520
    ISLAND_HEIGHT = 62
    WIDTH_BY_ITEM_COUNT = {
        1: 148,
        2: 182,
        3: 214,
    }

    def __init__(self, device_name: str, battery: dict, threshold: int,
                 position: str = "top", island: bool = False):
        super().__init__(None)

        del threshold
        self._device_name = device_name or ""
        self._position = "bottom" if position == "bottom" else "top"
        self._island = bool(island)
        self._show_animation = None
        self._hide_animation = None
        self._hide_timer = QTimer(self)
        self._hide_timer.setSingleShot(True)
        self._hide_timer.timeout.connect(self.hide_overlay)

        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.Tool
            | Qt.WindowType.WindowStaysOnTopHint
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating)
        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)

        frame = _IslandFrame(self) if self._island else QFrame(self)
        frame.setObjectName("lowBatteryOverlayFrame")
        if self._island:
            frame_css = f"""
            #lowBatteryOverlayFrame {{
                background: transparent;
                border: none;
                border-radius: 0;
            }}
            """
        else:
            frame_css = """
            #lowBatteryOverlayFrame {
                background-color: #17191d;
                border: 1px solid rgba(255, 255, 255, 38);
                border-radius: 14px;
            }
            """
        frame.setStyleSheet(f"""
            {frame_css}
            QLabel {{
                color: #f4f6f8;
                background: transparent;
            }}
            QLabel[role="title"] {{
                font-size: {13 if self._island else 12}px;
                font-weight: 600;
            }}
            QLabel[role="value"] {{
                font-size: {14 if self._island else 13}px;
                font-weight: 600;
            }}
        """)
        root.addWidget(frame)

        if self._island:
            layout = QHBoxLayout(frame)
            layout.setContentsMargins(60, 12, 60, 13)
            layout.setSpacing(14)
            layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

            layout.addStretch(1)
            title = QLabel(device_name or "OpenFreebuds", frame)
            title.setProperty("role", "title")
            title.setAlignment(Qt.AlignmentFlag.AlignCenter)
            title.setMaximumHeight(20)
            title.setMaximumWidth(170)
            layout.addWidget(title)

            battery_layout = QHBoxLayout()
            battery_layout.setSpacing(8)
            battery_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
            layout.addLayout(battery_layout)
            layout.addStretch(1)
        else:
            layout = QVBoxLayout(frame)
            layout.setContentsMargins(14, 10, 14, 10)
            layout.setSpacing(7)

            title = QLabel(device_name or "OpenFreebuds", frame)
            title.setProperty("role", "title")
            title.setAlignment(Qt.AlignmentFlag.AlignCenter)
            title.setMaximumHeight(20)
            title.setMaximumWidth(170)
            layout.addWidget(title)

            battery_layout = QHBoxLayout()
            battery_layout.setSpacing(8)
            battery_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
            layout.addLayout(battery_layout)

        battery_items = self._battery_items(battery)
        if self._island:
            # HUAWEI-style circular gauges. Earbuds get three rings (left,
            # right, case); headphones and neckbands have a single battery, so
            # they get one ring with the matching device glyph inside.
            def level(key):
                v = battery.get(key)
                return v if isinstance(v, int) and not isinstance(v, bool) else None

            # show a ring for every battery the device actually reports: three
            # for a full TWS set, fewer when one earbud or the case is unknown
            known = [(key, level(key)) for key in ("left", "right", "case")
                     if level(key) is not None]
            has_earbuds = bool(known)
            if known:
                rings = known
            else:
                value = None
                for key in ("global", "left", "right", "case"):
                    if isinstance(battery.get(key), int) and not isinstance(battery.get(key), bool):
                        value = battery[key]
                        break
                rings = [(self._device_glyph_kind(), value)] if value is not None else []
            for key, value in rings:
                battery_layout.addWidget(_RingItem(key, value, frame))
        else:
            for key, value in battery_items:
                item = QHBoxLayout()
                item.setSpacing(4)
                item.setAlignment(Qt.AlignmentFlag.AlignCenter)

                icon = QLabel(frame)
                icon_size = 18
                icon.setFixedSize(icon_size, icon_size)
                icon_pixmap = self._battery_icon(key, icon_size)
                if icon_pixmap is not None:
                    icon.setPixmap(icon_pixmap)
                item.addWidget(icon)

                value_label = QLabel(f"{value}%", frame)
                value_label.setProperty("role", "value")
                value_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
                value_label.setStyleSheet(f"color: {self._battery_value_color(key, value)};")
                item.addWidget(value_label)

                battery_layout.addLayout(item)

        if self._island:
            self.setFixedWidth(self.ISLAND_WIDTH)
            self.adjustSize()
            # grow the pill if the platform font needs more room than the
            # designed height, the shape scales with the widget
            self.setFixedHeight(max(self.ISLAND_HEIGHT, self.sizeHint().height()))
        else:
            self.setFixedWidth(self.WIDTH_BY_ITEM_COUNT.get(len(battery_items), 214))
            self.adjustSize()

    def show_overlay(self):
        screen = QGuiApplication.primaryScreen()
        geometry = screen.availableGeometry()
        x = geometry.x() + (geometry.width() - self.width()) // 2
        if self._position == "bottom":
            visible_y = geometry.y() + geometry.height() - self.height() - self.TOP_MARGIN
            hidden_y = geometry.y() + geometry.height() + 10
        elif self._island:
            visible_y = geometry.y()
            hidden_y = geometry.y() - self.height() - 10
        else:
            visible_y = geometry.y() + self.TOP_MARGIN
            hidden_y = visible_y - self.height() - self.SLIDE_OFFSET

        self.move(x, hidden_y)
        self.show()
        self.raise_()

        self._show_animation = QPropertyAnimation(self, b"pos", self)
        self._show_animation.setDuration(self.SHOW_DURATION_MS)
        self._show_animation.setStartValue(QPoint(x, hidden_y))
        self._show_animation.setEndValue(QPoint(x, visible_y))
        self._show_animation.setEasingCurve(QEasingCurve.Type.OutCubic)
        self._show_animation.finished.connect(lambda: self._hide_timer.start(self.DISPLAY_MS))
        self._show_animation.start()

    def hide_overlay(self):
        if not self.isVisible():
            return

        self._hide_timer.stop()
        if self._position == "bottom":
            screen = QGuiApplication.primaryScreen().availableGeometry()
            end_pos = QPoint(self.x(), screen.y() + screen.height() + 10)
        else:
            end_pos = QPoint(self.x(), self.y() - self.height() - self.SLIDE_OFFSET)
        self._hide_animation = QPropertyAnimation(self, b"pos", self)
        self._hide_animation.setDuration(self.HIDE_DURATION_MS)
        self._hide_animation.setStartValue(self.pos())
        self._hide_animation.setEndValue(end_pos)
        self._hide_animation.setEasingCurve(QEasingCurve.Type.InCubic)
        self._hide_animation.finished.connect(self.close)
        self._hide_animation.start()

    def closeEvent(self, event):
        self._hide_timer.stop()
        if self._show_animation is not None:
            self._show_animation.stop()
        if self._hide_animation is not None:
            self._hide_animation.stop()
        event.accept()

    def _battery_items(self, battery: dict):
        if all(key in battery for key in ("left", "right", "case")):
            return [
                ("left", battery["left"]),
                ("right", battery["right"]),
                ("case", battery["case"]),
            ]

        rows = []
        for key in ("left", "right", "case", "global"):
            if key in battery:
                rows.append((key, battery[key]))

        return rows or [("global", "--")]

    @staticmethod
    def _device_glyph_kind() -> str:
        """Ring glyph for devices without left/right/case batteries.

        The same headphones icon is used for both the over-ear Studio and the
        FreeLace neckbands, that is what the designer asked for.
        """
        return "headphones"

    @classmethod
    def _battery_icon(cls, key: str, size: int = 18):
        icon_name = {
            "left": "batt_l",
            "right": "batt_r",
            "case": "batt_c",
            "global": "batt_c",
        }.get(key, "batt_c")

        try:
            return get_img_colored(icon_name, cls.ICON_COLOR, "icon/main_window", (size, size))
        except Exception:
            return None

    @classmethod
    def _battery_value_color(cls, key: str, value):
        if key not in ("left", "right") or isinstance(value, bool) or not isinstance(value, int):
            return cls.VALUE_COLOR_DEFAULT
        if value <= 10:
            return cls.VALUE_COLOR_CRITICAL
        if value <= 20:
            return cls.VALUE_COLOR_WARNING
        return cls.VALUE_COLOR_DEFAULT
