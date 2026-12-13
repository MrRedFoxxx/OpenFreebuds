import asyncio
import time
from typing import Optional

from PIL import ImageQt
from PyQt6.QtGui import QIcon
from PyQt6.QtWidgets import QSystemTrayIcon
from qasync import asyncSlot

from openfreebuds import IOpenFreebuds, OfbEventKind
from openfreebuds.exceptions import OfbServerDeadError
from openfreebuds.utils.logger import create_logger
from openfreebuds_qt.config.main import OfbQtConfigParser
from openfreebuds_qt.generic import IOfbQtApplication
from openfreebuds_qt.generic import IOfbTrayIcon
from openfreebuds_qt.tray.menu import OfbQtTrayMenu
from openfreebuds_qt.tray.battery import battery_levels, battery_style, percentage_icon
from openfreebuds_qt.utils import OfbCoreEvent, qt_error_handler, create_tray_icon

try:
    from openfreebuds_qt.app.widget.low_battery_overlay import LowBatteryOverlay
except ImportError:
    LowBatteryOverlay = None

try:
    from openfreebuds_qt.app.widget.device_card_overlay import DeviceCardOverlay
except ImportError:
    DeviceCardOverlay = None

STATE_CONNECTED = "connected"

# Device-info TLV 0x19 (submodel id) -> colourway, used to pick clip file names.
# Values come from HUAWEI's own resource config for FreeBuds Pro 5 (00016D).
SUBMODEL_COLORS = {
    "01": "white",
    "07": "purple",
    "0e": "dark",
    "14": "special",
    "17": "rosegold",
}

# device name (lowercase) -> clip name prefix, must match scripts/fetch_popup_clips.py
MODEL_SLUGS = (
    # specific models first: "FreeLace Pro 2" also contains "pro 2", so a naive
    # order would resolve it to FreeBuds Pro 2 and show the wrong animation
    ("earbuds 2 lite", "freebuds4i"),
    ("earbuds 2 se", "freebuds4i"),
    ("earbuds 2", "freebuds4i"),
    ("freelace pro 2", "freelacepro2"),
    ("freelace pro", "freelacepro"),
    ("freeclip 2", "freeclip2"),
    ("freeclip", "freeclip"),
    ("studio", "freebudsstudio"),
    ("pro 5", "freebudspro5"),
    ("pro 4", "freebudspro4"),
    ("pro 3", "freebudspro3"),
    ("pro 2", "freebudspro2"),
    ("freebuds pro", "freebudspro"),
    ("6i", "freebuds6i"),
    ("5i", "freebuds5i"),
    ("4i", "freebuds4i"),
    ("se 4", "freebudsse4"),
    ("se 2", "freebudsse2"),
    ("freebuds 3", "freebuds3"),
    ("freebuds se", "freebudsse"),
)

log = create_logger("OfbTrayIcon")


class OfbTrayIcon(IOfbTrayIcon):
    """
    OpenFreebuds Tray icon implementation
    """

    def __init__(self, context: IOfbQtApplication):
        super().__init__(None)

        self._last_tooltip = ""

        # noinspection PyUnresolvedReferences
        self.activated.connect(self._on_click)

        self.ctx = context
        self.ofb = context.ofb
        self.config = OfbQtConfigParser.get_instance()

        self.ui_update_task: Optional[asyncio.Task] = None
        self._low_battery_overlay = None
        self._low_battery_alert_shown = {
            10: False,
            20: False,
        }
        self._low_battery_device_addr = ""
        # monotonic timestamp until which the legacy low-battery popup is
        # suppressed: the connect popup already shows the same levels
        self._low_battery_popup_guard_until = 0.0
        self._battery_summary_device_addr = ""
        self._battery_summary_overlay_shown = False
        self._device_card_overlay = None
        self._device_card_shown_for = ""

        self.menu = OfbQtTrayMenu(self, self.ctx, self.ofb)
        self.setContextMenu(self.menu)
        self._battery_icons = {}
        self._battery_icon_values = {}

    @asyncSlot(QSystemTrayIcon.ActivationReason)
    async def _on_click(self, reason):
        if (
            reason == self.ActivationReason.Trigger
            and await self.ofb.get_state() == self.ofb.STATE_CONNECTED
        ):
            async with qt_error_handler("OfbTrayIcon_OnClick", self.ctx):
                tray_shortcut = self.config.get("ui", "tray_shortcut", "next_mode")
                await self.ofb.run_shortcut(tray_shortcut)

    async def boot(self):
        """
        Will start UI update loop and perform other preparations on boot
        """
        async with qt_error_handler("OfbTrayIcon_Boot", self.ctx):
            if self.ui_update_task is None:
                self.ui_update_task = asyncio.create_task(self._update_loop())

            await self._update_ui(OfbCoreEvent(None))

    async def close(self):
        """
        Will stop UI update loop
        """
        for icon in self._battery_icons.values():
            icon.hide()
        if self.ui_update_task is not None:
            self.ui_update_task.cancel()
            await self.ui_update_task
            self.ui_update_task = None

    async def _update_ui(self, event: OfbCoreEvent):
        """
        UI update callback
        """

        state = await self.ofb.get_state()

        # Update icon
        icon = create_tray_icon(self.config.get_tray_icon_theme(),
                                state,
                                await self.ofb.get_property("battery", "global", 0),
                                await self.ofb.get_property("anc", "mode", "normal"))
        pixmap = QIcon(ImageQt.toqpixmap(icon))
        self.setIcon(pixmap)
        await self._update_battery_icons(state)

        # Update menu and tooltip
        if state == IOpenFreebuds.STATE_CONNECTED:
            self.setToolTip(await self._get_tooltip_text(event))
        elif state == IOpenFreebuds.STATE_WAIT:
            self.setToolTip(self.tr("OpenFreebuds: Connecting to device…"))
        else:
            self.setToolTip("OpenFreebuds")

        if state == IOpenFreebuds.STATE_CONNECTED:
            summary_shown = False
            if event.kind_match(OfbEventKind.STATE_CHANGED) or event.is_changed("battery", ""):
                summary_shown = await self._check_battery_summary_overlay()
            if event.kind_match(OfbEventKind.STATE_CHANGED) or event.is_changed("battery", ""):
                await self._check_device_card()
            if event.is_changed("battery", "") and not summary_shown:
                await self._check_low_battery_overlay()
        else:
            self._reset_low_battery_alerts()
            self._reset_battery_summary_overlay()
            self._device_card_shown_for = ""

        await self.menu.on_core_event(event, state)

    async def _update_battery_icons(self, state):
        levels = {}
        if state == IOpenFreebuds.STATE_CONNECTED and self.config.get(
            "ui", "tray_battery_percentages", False
        ):
            levels = battery_levels(await self.ofb.get_property("battery"))
        labels = {
            "left": self.tr("Left earbud"),
            "right": self.tr("Right earbud"),
            "case": self.tr("Charging case"),
        }
        theme = self.config.get_tray_icon_theme() if levels else None
        device_name, _ = await self.ofb.get_device_tags() if levels else ("", "")
        for key, icon in self._battery_icons.items():
            if key not in levels:
                icon.hide()
        for key, level in levels.items():
            text_color, background_color, transparent, font_scale, bold = battery_style(self.config, key)
            if transparent:
                background_color = None
            if key not in self._battery_icons:
                icon = QSystemTrayIcon(self)
                icon.setContextMenu(self.menu)
                icon.activated.connect(self._on_battery_click)
                self._battery_icons[key] = icon
            icon = self._battery_icons[key]
            appearance = (level, theme, text_color, background_color, font_scale, bold)
            if self._battery_icon_values.get(key) != appearance:
                icon.setIcon(percentage_icon(*appearance))
                self._battery_icon_values[key] = appearance
            icon.setToolTip(f"{device_name} — {labels[key]}: {level}%")
            icon.show()

    def _on_battery_click(self, reason):
        if reason == self.ActivationReason.Trigger:
            self.ctx.main_window.show()
            self.ctx.main_window.raise_()
            self.ctx.main_window.activateWindow()

    async def _get_tooltip_text(self, event: OfbCoreEvent):
        """
        Create tooltip text for tray icon
        """
        if event.is_changed("battery") or event.kind_match(OfbEventKind.DEVICE_CHANGED) or self._last_tooltip == "":
            device_name, _ = await self.ofb.get_device_tags()
            battery = await self.ofb.get_property("battery", "global", "--")
            self._last_tooltip = f"{device_name}: {battery}%"

        return self._last_tooltip

    async def _check_battery_summary_overlay(self):
        # superseded by the configurable connect popup (see _show_connect_popup)
        return False

        battery = await self.ofb.get_property("battery")
        if battery is None:
            return False

        device_name, device_addr = await self.ofb.get_device_tags()
        if device_addr != self._battery_summary_device_addr:
            self._battery_summary_device_addr = device_addr
            self._battery_summary_overlay_shown = False

        if self._battery_summary_overlay_shown:
            return False

        self._battery_summary_overlay_shown = True
        self._show_low_battery_overlay(device_name, battery, 0)
        return True

    async def _check_low_battery_overlay(self):
        if not self.config.get("ui", "low_battery_overlay", True):
            return
        if time.monotonic() < self._low_battery_popup_guard_until:
            return

        battery = await self.ofb.get_property("battery")
        if battery is None:
            return

        device_name, device_addr = await self.ofb.get_device_tags()
        if device_addr != self._low_battery_device_addr:
            self._low_battery_device_addr = device_addr
            self._reset_low_battery_alerts()

        min_battery = self._get_min_battery_level(battery)
        if min_battery is None:
            return

        if min_battery > 25:
            self._low_battery_alert_shown[20] = False
        if min_battery > 15:
            self._low_battery_alert_shown[10] = False

        threshold = None
        if min_battery <= 10:
            threshold = 10
        elif min_battery <= 20:
            threshold = 20

        if threshold is None or self._low_battery_alert_shown[threshold]:
            return

        self._low_battery_alert_shown[threshold] = True
        self._show_low_battery_overlay(device_name, battery, threshold)

    def _show_low_battery_overlay(self, device_name: str, battery: dict, threshold: int):
        if LowBatteryOverlay is None:
            log.warning("Low battery overlay is not available")
            return

        try:
            if self._low_battery_overlay is not None:
                self._low_battery_overlay.close()

            overlay = LowBatteryOverlay(device_name, battery, threshold)
            overlay.destroyed.connect(lambda _=None, current=overlay: self._on_low_battery_overlay_destroyed(current))
            self._low_battery_overlay = overlay
            overlay.show_overlay()
        except Exception:
            log.exception("Failed to show low battery overlay")

    def _on_low_battery_overlay_destroyed(self, overlay):
        if self._low_battery_overlay is overlay:
            self._low_battery_overlay = None

    async def show_low_battery_overlay_preview(self):
        if await self.ofb.get_state() == IOpenFreebuds.STATE_CONNECTED:
            device_name, _ = await self.ofb.get_device_tags()
        else:
            device_name = self.config.get("device", "name", "") or "HUAWEI FreeBuds Pro 5"
        self._show_low_battery_overlay(
            device_name,
            {
                "left": 10,
                "right": 20,
                "case": 42,
            },
            10,
        )

    def _reset_low_battery_alerts(self):
        self._low_battery_alert_shown[10] = False
        self._low_battery_alert_shown[20] = False

    def _reset_battery_summary_overlay(self):
        self._battery_summary_device_addr = ""
        self._battery_summary_overlay_shown = False

    async def _check_device_card(self):
        """
        Show the 'device appeared' card once per connection, if enabled.

        The state is chosen from the UI config: an address seen for the first time
        plays the pairing animation, a known one plays the connected loop.
        """
        if not self.config.get("ui", "device_card_on_connect", True):
            return False

        battery = await self.ofb.get_property("battery")
        if battery is None:
            return False

        device_name, device_addr = await self.ofb.get_device_tags()
        if not device_addr:
            return False
        if device_addr == self._device_card_shown_for:
            return False

        self._device_card_shown_for = device_addr
        submodel = await self.ofb.get_property("info", "submodel_id", "")
        # clip files are named by the TLV submodel id (e.g. "0e"), not by the
        # human colour name, so pass it through untouched
        color = str(submodel or "").strip().lower()
        color_name = SUBMODEL_COLORS.get(color, "")
        model = self._model_slug(device_name)
        log.info(f"Device colourway: submodel={submodel!r} -> "
                 f"{(color_name or 'unknown')} (suffix {color or '-'}), "
                 f"model slug={model or 'unknown'}")
        if color and self.config.get("ui", "last_color", "") != color:
            self.config.set("ui", "last_color", color)
            self.config.save()
        self._show_device_card(device_name, battery, color, model)
        # our popup shows the battery levels already; without this guard the
        # legacy popup fires right after it on the same connect event
        self._low_battery_popup_guard_until = time.monotonic() + 20.0
        return True

    @staticmethod
    def _model_slug(device_name: str) -> str:
        name = (device_name or "").lower()
        for marker, slug in MODEL_SLUGS:
            if marker in name:
                return slug
        return ""

    def _connect_popup_style(self) -> str:
        style = self.config.get("ui", "connect_popup_battery_style", "fork")
        return style if style in ("fork", "huawei", "island") else "fork"

    def _show_device_card(self, device_name: str, battery: dict,
                          color: str = "", model: str = ""):
        """
        Show the connect popup in either appearance:

        - `fork`   - original OpenFreebuds overlay, battery levels only;
        - `huawei` - big card with the product render, like on the phone.
        """
        position = self.config.get("ui", "connect_popup_position", "bottom")
        style = self._connect_popup_style()
        log.info(f"Connect popup: style={style}, position={position}")

        try:
            if self._device_card_overlay is not None:
                self._device_card_overlay.close()
        except Exception:
            log.exception("Failed to close previous popup")

        if style in ("fork", "island"):
            if LowBatteryOverlay is None:
                log.warning("Connect popup overlay is not available")
                return
            try:
                is_island = style == "island"
                overlay = LowBatteryOverlay(device_name, battery, 0,
                                            position="top" if is_island else position,
                                            island=is_island)
                overlay.destroyed.connect(
                    lambda _=None, current=overlay: self._on_device_card_destroyed(current))
                self._device_card_overlay = overlay
                overlay.show_overlay()
            except Exception:
                log.exception("Failed to show OpenFreebuds connect popup")
            return

        if DeviceCardOverlay is None:
            log.warning("Device card overlay is not available")
            return

        try:
            card = DeviceCardOverlay(device_name, battery, color=color, model=model,
                                     position=position)
            card.destroyed.connect(lambda _=None, current=card: self._on_device_card_destroyed(current))
            self._device_card_overlay = card
            card.show_card()
        except Exception:
            log.exception("Failed to show device card")

    def _on_device_card_destroyed(self, card):
        if self._device_card_overlay is card:
            self._device_card_overlay = None

    async def show_device_card_preview(self):
        """
        Show the connect card with sample data, even when nothing is connected.

        That way the appearance settings can be checked from the settings dialog,
        which is exactly where a user picks a style.
        """
        connected = await self.ofb.get_state() == IOpenFreebuds.STATE_CONNECTED
        device_name = ""
        color = ""

        if connected:
            device_name, _ = await self.ofb.get_device_tags()
            submodel = await self.ofb.get_property("info", "submodel_id", "")
            color = str(submodel or "").strip().lower()

        if not device_name:
            device_name = self.config.get("device", "name", "") or "HUAWEI FreeBuds Pro 5"
        model = self._model_slug(device_name)
        if not color:
            color = self._pick_preview_colour(model)
        log.info(f"Device card preview: name={device_name!r}, model={model!r}, "
                 f"colour={color!r}, connected={connected}")
        self._show_device_card(
            device_name,
            {"left": 100, "right": 97, "case": 59},
            color,
            model,
        )

    def _pick_preview_colour(self, model: str) -> str:
        """Last used colourway if we have art for it, otherwise any clip."""
        if not model:
            return ""
        try:
            from openfreebuds_qt.constants import ASSETS_PATH
            known = ASSETS_PATH / "popup"
        except Exception:
            return ""

        last = self.config.get("ui", "last_color", "")
        if last and ((known / f"connected_{model}_{last}.webp").exists()
                     or (known / f"{model}_{last}.png").exists()):
            return last

        candidates = sorted(known.glob(f"connected_{model}_*.webp")) \
            + sorted(known.glob(f"{model}_*.png"))
        if not candidates:
            return ""
        return candidates[0].stem.split("_")[-1]

    @staticmethod
    def _get_min_battery_level(battery: dict):
        levels = []
        for key in ("left", "right", "case", "global"):
            value = battery.get(key)
            if isinstance(value, bool):
                continue
            if isinstance(value, int):
                levels.append(value)
            elif isinstance(value, str) and value.isdigit():
                levels.append(int(value))

        if not levels:
            return None
        return min(levels)

    async def _update_loop(self):
        """
        Background task that will subscribe to core event bus and watch
        for changes to perform tray UI update when something changes.
        """

        async with qt_error_handler("OfbTrayIcon_EventLoop", self.ctx):
            member_id = await self.ofb.subscribe()
            log.info(f"Tray update loop started, member_id={member_id}")

            try:
                while True:
                    kind, *args = await self.ofb.wait_for_event(member_id)
                    event = OfbCoreEvent(kind, *args)

                    if event.kind_match(OfbEventKind.QT_BRING_SETTINGS_UP):
                        self.ctx.main_window.show()
                        self.ctx.main_window.activateWindow()

                    if event.kind_match(OfbEventKind.STATE_CHANGED) and args[0] == IOpenFreebuds.STATE_DESTROYED:
                        raise OfbServerDeadError("Server going to exit")

                    if event.kind_in([
                        OfbEventKind.STATE_CHANGED,
                        OfbEventKind.DEVICE_CHANGED,
                        OfbEventKind.QT_SETTINGS_CHANGED,
                        OfbEventKind.PROPERTY_CHANGED,
                    ]):
                        await self._update_ui(event)
            except asyncio.CancelledError:
                await self.ofb.unsubscribe(member_id)
            except OfbServerDeadError:
                log.info("Server is dead, exiting now…")
                self.ui_update_task = None
                await self.ctx.exit(1)
