"""
HUAWEI-style connect popup: the big card with the earbuds render, battery
indicators below each object and the device name at the bottom.

Looks like the phone popup (see _research/shots/11_main_connected.png), but
painted on the desktop: the render is the real thing, played through QMovie from
clips pre-rendered from HUAWEI's own product resources (assets/popup/README.md).

The original OpenFreebuds appearance (no product images, just battery levels) is
`LowBatteryOverlay`, selected by the `ui.connect_popup_battery_style` config key.

    card = DeviceCardOverlay("HUAWEI FreeBuds Pro 5", {"left": 94, "case": 58})
    card.show_card()
"""
import os
from pathlib import Path
from typing import Optional

from PyQt6.QtCore import (
    QEasingCurve,
    QPoint,
    QPropertyAnimation,
    QRectF,
    Qt,
    QTimer,
    pyqtProperty,
)
from PyQt6.QtGui import (
    QColor,
    QFontMetrics,
    QImage,
    QFont,
    QGuiApplication,
    QMovie,
    QPainter,
    QPainterPath,
    QPen,
    QPixmap,
)
from PyQt6.QtWidgets import QWidget

from openfreebuds_qt.constants import ASSETS_PATH

STATE_CONNECTED = "connected"

# a single looping clip: the card only ever appears for a device that connects
CLIPS = {
    STATE_CONNECTED: ["connected.webp"],
}


class DeviceCardOverlay(QWidget):
    CARD_WIDTH = 420
    CARD_HEIGHT = 372
    RADIUS = 30
    SHOW_DURATION_MS = 340
    HIDE_DURATION_MS = 280
    DISPLAY_MS = 3300
    SLIDE_OFFSET = 96

    BG = QColor(43, 43, 43, 246)
    BORDER = QColor(255, 255, 255, 20)
    TEXT = QColor(240, 242, 245)
    MUTED = QColor(150, 156, 164)
    BATTERY = QColor(146, 224, 90)

    ART_TOP = 12
    ART_H = 214
    LEVEL_ICON_Y = 254
    LEVEL_TEXT_Y = 271
    NAME_Y = CARD_HEIGHT - 44

    # fallback object centres, real ones are measured from the render
    BUDS_CX = 0.30
    CASE_CX = 0.73

    # battery gauge geometry, identical for earbuds and case
    LEVEL_BODY_W = 20.0
    LEVEL_BODY_H = 10.0
    LEVEL_NUB_W = 2.5
    LEVEL_NUB_H = 4.5
    LEVEL_GAP = 5.0
    LEVEL_TEXT_PX = 13

    def __init__(
            self,
            device_name: str,
            battery: Optional[dict] = None,
            state: str = STATE_CONNECTED,
            color: str = "",
            model: str = "",
            position: str = "bottom",
    ):
        super().__init__(None)

        self._name = device_name or "HUAWEI FreeBuds"
        self._battery = battery or {}
        self._state = state
        self._color = color
        self._model = model
        self._position = "top" if position == "top" else "bottom"

        self._card_opacity = 1.0
        self._content_opacity = 0.0
        self._frame_rect = QRectF()
        self._static_mode = False
        # centres of the earbuds and the case inside the render, as fractions of
        # the drawn art width; filled in from the first painted frame
        self._left_frac = 0.06
        self._right_frac = 0.20
        self._case_frac = self.CASE_CX
        self._anchors_measured = False

        self._movie: Optional[QMovie] = None
        self._played = 0
        self._queue: list[str] = []

        self._hide_timer = QTimer(self)
        self._hide_timer.setSingleShot(True)
        self._hide_timer.timeout.connect(self.hide_card)

        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.Tool
            | Qt.WindowType.WindowStaysOnTopHint
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating)
        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        self.setFixedSize(self.CARD_WIDTH, self.CARD_HEIGHT)

    # -- public API ----------------------------------------------------------
    def show_card(self):
        screen = QGuiApplication.primaryScreen()
        geometry = screen.availableGeometry()
        x = geometry.x() + (geometry.width() - self.width()) // 2
        if self._position == "top":
            visible_y = geometry.y() + 24
            hidden_y = geometry.y() - self.height() - 10
        else:
            visible_y = geometry.y() + geometry.height() - self.height() - self.SLIDE_OFFSET
            hidden_y = geometry.y() + geometry.height() + 10

        self.move(x, hidden_y)
        self.show()
        self.raise_()
        self._start_clips()

        slide = QPropertyAnimation(self, b"pos", self)
        slide.setDuration(self.SHOW_DURATION_MS)
        slide.setStartValue(QPoint(x, hidden_y))
        slide.setEndValue(QPoint(x, visible_y))
        slide.setEasingCurve(QEasingCurve.Type.OutCubic)
        slide.start()

        fade = QPropertyAnimation(self, b"cardOpacity", self)
        fade.setDuration(240)
        fade.setStartValue(0.0)
        fade.setEndValue(1.0)
        fade.start()

        content = QPropertyAnimation(self, b"contentOpacity", self)
        content.setDuration(320)
        content.setStartValue(0.0)
        content.setEndValue(1.0)
        QTimer.singleShot(420, content.start)

    def set_battery(self, battery: Optional[dict]):
        self._battery = battery or {}
        self.update()

    def hide_card(self):
        if not self.isVisible():
            return

        self._hide_timer.stop()
        geometry = QGuiApplication.primaryScreen().availableGeometry()
        if self._position == "top":
            end_pos = QPoint(self.x(), geometry.y() - self.height() - 10)
        else:
            end_pos = QPoint(self.x(), geometry.y() + geometry.height() + 10)

        hide = QPropertyAnimation(self, b"pos", self)
        hide.setDuration(self.HIDE_DURATION_MS)
        hide.setStartValue(self.pos())
        hide.setEndValue(end_pos)
        hide.setEasingCurve(QEasingCurve.Type.InCubic)
        hide.finished.connect(self.close)
        hide.start()

        fade = QPropertyAnimation(self, b"cardOpacity", self)
        fade.setDuration(240)
        fade.setStartValue(self._card_opacity)
        fade.setEndValue(0.0)
        fade.start()

    def closeEvent(self, event):
        self._hide_timer.stop()
        self._stop_clips()
        event.accept()

    # -- clip playback -------------------------------------------------------
    def _clips_dir(self) -> Path:
        override = os.environ.get("OFB_POPUP_ASSETS")
        return Path(override) if override else ASSETS_PATH / "popup"

    def _clip_names(self) -> list[str]:
        """
        Clip file names for the current state, model and colourway.

        Candidates are tried in order of specificity, so a fork can ship art for
        a single model in a single colour (or thousands of files) without code
        changes: connected_freebudspro5_0e -> connected_freebudspro5 ->
        connected_0e -> connected.
        """
        suffixes = []
        if self._model:
            # a known model must not borrow another model's animation: if its own
            # clip is missing, fall back to the static render instead
            if self._color:
                suffixes.append(f"_{self._model}_{self._color}")
            suffixes.append(f"_{self._model}")
        else:
            if self._color:
                suffixes.append(f"_{self._color}")
            suffixes.append("")

        directory = self._clips_dir()
        names = []
        for base in CLIPS.get(self._state, []):
            stem = base[:-len(".webp")]
            for suffix in suffixes:
                candidate = f"{stem}{suffix}.webp"
                if (directory / candidate).exists():
                    names.append(candidate)
                    break
            else:
                # colourway unknown (device-info not read yet) or missing:
                # borrow any clip of this model instead of showing no art
                if self._model:
                    fallback = sorted(directory.glob(f"{stem}_{self._model}_*.webp"))
                    if fallback:
                        names.append(fallback[0].name)
        return names

    def _static_path(self) -> Optional[Path]:
        """Static render for models that have no popup clip at all."""
        directory = self._clips_dir()
        candidates = []
        if self._model and self._color:
            candidates.append(f"{self._model}_{self._color}.png")
        if self._model:
            candidates.append(f"{self._model}.png")
        if self._color:
            candidates.append(f"{self._color}.png")
        for name in candidates:
            path = directory / name
            if path.exists():
                return path
        if self._model:
            fallback = sorted(directory.glob(f"{self._model}_*.png"))
            if fallback:
                return fallback[0]
        return None

    def _start_clips(self):
        self._queue = self._clip_names()
        self._next_clip()
        if self._movie is None:
            # no animated clip for this device: keep the plain timeout
            self._hide_timer.start(self.DISPLAY_MS)

    def _next_clip(self):
        self._stop_clips()
        if not self._queue:
            self.update()
            return
        name = self._queue.pop(0)
        movie = QMovie(str(self._clips_dir() / name))
        if not movie.isValid():
            self._next_clip()
            return
        movie.setCacheMode(QMovie.CacheMode.CacheNone)
        self._movie = movie
        self._played = 0
        movie.frameChanged.connect(self._on_frame)
        movie.start()
        self._schedule_hide_for_clip(movie)
        self.update()

    def _schedule_hide_for_clip(self, movie: QMovie):
        """
        Safety timeout only: the card is normally closed when the clip finishes
        its first loop (see _on_frame), this timer just covers a stalled movie.
        """
        frames = movie.frameCount()
        delay = movie.nextFrameDelay()
        if frames > 0 and delay > 0:
            self._hide_timer.start(max(6000, frames * max(delay, 33) * 2 + 500))

    def _on_frame(self, num):
        self._played += 1
        if self._queue and self._movie is not None and self._played >= self._movie.frameCount():
            self._next_clip()
            return
        # QMovie emits frame 0 again when the loop wraps: that is the moment the
        # animation has played exactly once, so close the card right there
        if num == 0 and self._played > 1:
            self.hide_card()
            return
        self.update()

    def _stop_clips(self):
        if self._movie is not None:
            self._movie.stop()
            self._movie.deleteLater()
            self._movie = None

    # -- animated properties -------------------------------------------------
    @pyqtProperty(float)
    def cardOpacity(self):
        return self._card_opacity

    @cardOpacity.setter
    def cardOpacity(self, value):
        self._card_opacity = value
        self.update()

    @pyqtProperty(float)
    def contentOpacity(self):
        return self._content_opacity

    @contentOpacity.setter
    def contentOpacity(self, value):
        self._content_opacity = value
        self.update()

    # -- painting ------------------------------------------------------------
    def _art_pixmap(self) -> Optional[QPixmap]:
        pixmap = None
        self._static_mode = False
        if self._movie is not None:
            pixmap = self._movie.currentPixmap()
            if pixmap.isNull():
                pixmap = None
        if pixmap is None:
            static = self._static_path()
            if static is not None:
                pixmap = QPixmap(str(static))
                if pixmap.isNull():
                    pixmap = None
                else:
                    self._static_mode = True
        return pixmap

    def paintEvent(self, event):
        del event
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        painter.setOpacity(self._card_opacity)

        card = QPainterPath()
        card.addRoundedRect(QRectF(0.5, 0.5, self.width() - 1, self.height() - 1),
                            self.RADIUS, self.RADIUS)
        painter.fillPath(card, self.BG)
        painter.setPen(QPen(self.BORDER, 1))
        painter.drawPath(card)

        self._frame_rect = QRectF()
        pixmap = self._art_pixmap()
        art_box = QRectF(14, self.ART_TOP, self.width() - 28, self.ART_H)
        if pixmap is not None:
            if not self._anchors_measured:
                self._measure_anchors(pixmap)
            ratio = min(art_box.width() / pixmap.width(), art_box.height() / pixmap.height())
            draw_w, draw_h = pixmap.width() * ratio, pixmap.height() * ratio
            target = QRectF(art_box.center().x() - draw_w / 2,
                            art_box.center().y() - draw_h / 2 + 6, draw_w, draw_h)
            painter.drawPixmap(target, pixmap, QRectF(pixmap.rect()))
            self._frame_rect = target

        painter.setOpacity(self._card_opacity * self._content_opacity)
        self._draw_levels(painter)
        self._draw_name(painter)
        painter.end()

    def _measure_anchors(self, pixmap: QPixmap):
        """
        Measure fixed slots for the battery row: left earbud, right earbud and
        charging case centres, taken from the render itself.

        The render usually contains three separate silhouettes; the case is the
        rightmost one. Slots never move afterwards, a missing value simply
        leaves its slot empty.
        """
        self._anchors_measured = True
        image = pixmap.toImage().convertToFormat(QImage.Format.Format_RGBA8888)
        width, height = image.width(), image.height()
        if width < 40 or height < 20:
            return

        step_x = max(1, width // 160)
        step_y = max(1, height // 48)
        columns = []
        for x in range(0, width, step_x):
            opacity = 0
            for y in range(0, height, step_y):
                opacity += image.pixelColor(x, y).alpha()
            columns.append(opacity)

        peak = max(columns) if columns else 0
        if peak <= 0:
            return
        threshold = peak * 0.22
        content = [i for i, value in enumerate(columns) if value > threshold]
        if not content:
            return

        def centre(indices):
            return (min(indices) + max(indices)) / 2 * step_x / width

        # split content into contiguous runs
        runs = []
        current = [content[0]]
        for index in content[1:]:
            if index - current[-1] <= 2:
                current.append(index)
            else:
                runs.append(current)
                current = [index]
        runs.append(current)

        if len(runs) >= 3:
            buds_a, buds_b, case = runs[0], runs[1], runs[-1]
            self._left_frac = centre(buds_a)
            self._right_frac = centre(buds_b)
            self._case_frac = centre(case)
            return

        if len(runs) == 2:
            buds, case = runs[0], runs[1]
            self._case_frac = centre(case)
            # two earbuds may be merged in one silhouette: split at the darkest
            # column around its middle
            lo = buds[0] + int((buds[-1] - buds[0]) * 0.2)
            hi = buds[0] + int((buds[-1] - buds[0]) * 0.8)
            window = [i for i in buds if lo <= i <= hi] or buds
            valley = min(window, key=lambda i: columns[i])
            left = [i for i in buds if i <= valley]
            right = [i for i in buds if i >= valley]
            if len(left) >= 2 and len(right) >= 2:
                self._left_frac = centre(left)
                self._right_frac = centre(right)
            else:
                middle = centre(buds)
                self._left_frac = middle - 0.045
                self._right_frac = middle + 0.045
            return

        single = centre(runs[0])
        self._left_frac = single
        self._right_frac = single
        self._case_frac = single

    def _anchor(self, fraction: float) -> float:
        """Center of the earbuds / case object inside the drawn render."""
        if not self._frame_rect.isValid():
            return self.width() * fraction
        return self._frame_rect.x() + self._frame_rect.width() * fraction

    def _draw_levels(self, painter: QPainter):
        """
        Battery row: fixed slots under the left earbud, right earbud and case.

        Only values the device actually reported are drawn; a missing value
        leaves its slot empty instead of shifting its neighbours around.
        """
        def value(key):
            level = self._battery.get(key)
            if isinstance(level, int) and not isinstance(level, bool):
                return level
            return None

        left, right, case = value("left"), value("right"), value("case")
        buds = left if left is not None else right
        has_tws_slots = any(v is not None for v in (left, right, case))

        if not has_tws_slots:
            single = value("global")
            if single is not None:
                # headphones / neckbands: one gauge in the middle
                self._draw_level(painter, self.width() * 0.5, single)
            return

        gauge_width = self._gauge_width()
        centres = {}
        for key, frac in (("left", self._left_frac),
                          ("right", self._right_frac),
                          ("case", self._case_frac)):
            centres[key] = self._anchor(frac)

        # keep the two earbud gauges from overlapping, without moving them away
        # from their objects more than a couple of pixels
        if "left" in centres and "right" in centres:
            gap = centres["right"] - centres["left"]
            if gap < gauge_width + 3:
                middle = (centres["left"] + centres["right"]) / 2
                half = (gauge_width + 3) / 2
                centres["left"] = middle - half
                centres["right"] = middle + half

        margin = gauge_width / 2 + 4
        for key in ("left", "right", "case"):
            centres[key] = min(max(centres[key], margin), self.width() - margin)

        if left is not None:
            self._draw_level(painter, centres["left"], left)
        if right is not None:
            self._draw_level(painter, centres["right"], right)
        if case is not None:
            self._draw_level(painter, centres["case"], case)

    def _gauge_width(self) -> float:
        font = QFont("Segoe UI")
        font.setPixelSize(self.LEVEL_TEXT_PX)
        font.setWeight(QFont.Weight.DemiBold)
        text_w = QFontMetrics(font).horizontalAdvance("100 %")
        return max(self.LEVEL_BODY_W + self.LEVEL_NUB_W, float(text_w)) + 4.0

    def _draw_level(self, painter: QPainter, cx: float, level: int):
        """
        Phone-style gauge: battery icon centred at cx, percentage right below it.
        Both are centred on the measured object centre.
        """
        body_w, body_h = self.LEVEL_BODY_W, self.LEVEL_BODY_H
        nub_w, nub_h = self.LEVEL_NUB_W, self.LEVEL_NUB_H

        # icon + nub as one group, centred on cx
        icon_w = body_w + nub_w
        body = QRectF(cx - icon_w / 2, self.LEVEL_ICON_Y, body_w, body_h)

        painter.setPen(QPen(QColor(255, 255, 255, 120), 1.2))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawRoundedRect(body, 2.6, 2.6)

        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(self.BATTERY)
        fill_w = max(1.0, (body.width() - 3) * min(1.0, max(0.0, level / 100)))
        painter.drawRoundedRect(QRectF(body.left() + 1.5, body.top() + 1.5, fill_w,
                                       body.height() - 3), 1.6, 1.6)
        painter.drawRoundedRect(QRectF(body.right() + 1.5, body.center().y() - nub_h / 2,
                                       nub_w, nub_h), 1.0, 1.0)

        font = QFont("Segoe UI")
        font.setPixelSize(self.LEVEL_TEXT_PX)
        font.setWeight(QFont.Weight.DemiBold)
        painter.setFont(font)
        painter.setPen(self.TEXT)
        painter.drawText(QRectF(cx - 50, self.LEVEL_TEXT_Y, 100, 20),
                         Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignTop,
                         f"{level} %")

    def _draw_name(self, painter: QPainter):
        font = QFont("Segoe UI")
        font.setPixelSize(19)
        font.setWeight(QFont.Weight.DemiBold)
        painter.setFont(font)
        painter.setPen(self.TEXT)
        painter.drawText(QRectF(0, self.NAME_Y, self.width(), 30),
                         Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignTop,
                         self._name)
