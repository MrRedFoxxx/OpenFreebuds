from PyQt6.QtCore import QLocale
from PyQt6.QtWidgets import QCheckBox, QComboBox, QGridLayout, QGroupBox, QLabel, QPushButton, QSystemTrayIcon
from qasync import asyncSlot

from openfreebuds import OfbEventKind
from openfreebuds.shortcuts import OfbShortcuts
from openfreebuds.utils.logger import create_logger
from openfreebuds_backend import is_run_at_boot, set_run_at_boot, AUTOSTART_AVAILABLE, AUTOUPDATE_AVAILABLE
from openfreebuds_qt.app.module import OfbQtCommonModule
from openfreebuds_qt.config import OfbQtConfigParser
from openfreebuds_qt.designer.ui_settings import Ui_OfbQtUiSettingsModule
from openfreebuds_qt.qt_i18n import get_shortcut_names
from openfreebuds_qt.utils import blocked_signals, list_available_locales, OfbCoreEvent

log = create_logger("OfbQtUiSettingsModule")


class OfbQtUiSettingsModule(Ui_OfbQtUiSettingsModule, OfbQtCommonModule):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.shortcut_names = get_shortcut_names()
        self.available_shortcuts = OfbShortcuts.all()
        self.available_icons = ["auto", "light", "dark"]
        self.available_updater_policies = ["show", "check", "off"]
        self.available_locales = ["auto", *list_available_locales()]
        self.config = OfbQtConfigParser.get_instance()

        self.setupUi(self)

        with blocked_signals(self.updater_policy_picker):
            if AUTOUPDATE_AVAILABLE:
                self.updater_policy_picker.setCurrentIndex(
                    self.available_updater_policies.index(self.config.get("updater", "mode", "show"))
                )
            else:
                self.updater_policy_picker.setCurrentIndex(2)
                self.updater_policy_picker.setEnabled(False)

        with blocked_signals(self.tray_shortcut_picker):
            for shortcut in self.available_shortcuts:
                self.tray_shortcut_picker.addItem(self.shortcut_names.get(shortcut, shortcut))
            self.tray_shortcut_picker.setCurrentIndex(
                self.available_shortcuts.index(self.config.get("ui", "tray_shortcut", "next_mode"))
            )

        with blocked_signals(self.language_picker):
            for locale in self.available_locales:
                if locale == "auto":
                    continue
                name = QLocale(locale).nativeLanguageName()
                self.language_picker.addItem(name)

            self.language_picker.setCurrentIndex(
                self.available_locales.index(self.config.get("ui", "language", "auto"))
            )

        with blocked_signals(self.tray_icon_picker):
            self.tray_icon_picker.setCurrentIndex(
                self.available_icons.index(self.config.get("ui", "tray_icon_theme", "auto"))
            )

        with blocked_signals(self.tray_eq_toggle):
            self.tray_eq_toggle.setChecked(self.config.get("ui", "tray_show_equalizer", False))

        with blocked_signals(self.tray_dc_toggle):
            self.tray_dc_toggle.setChecked(self.config.get("ui", "tray_show_dual_connect", False))

        with blocked_signals(self.low_battery_overlay_toggle):
            self.low_battery_overlay_toggle.setChecked(self.config.get("ui", "low_battery_overlay", True))

        with blocked_signals(self.battery_overlay_on_connect_toggle):
            self.battery_overlay_on_connect_toggle.setChecked(
                self.config.get("ui", "battery_overlay_on_connect", False)
            )

        self.low_battery_overlay_test_button.setVisible(bool(getattr(self.ctx.args, "virtual_device", None)))
        # superseded by the "Show popup on connect" switch in the connect popup group
        self.battery_overlay_on_connect_toggle.setVisible(False)

        # Connect popup appearance: HUAWEI-style card or compact Dynamic Island
        self.popup_positions = ["bottom", "top"]
        self.popup_battery_styles = ["fork", "huawei", "island"]
        self._build_connect_popup_group()

    def _build_connect_popup_group(self):
        group = QGroupBox(self.tr("Connect popup card"), self)
        layout = QGridLayout(group)

        show_toggle = QCheckBox(self.tr("Show popup on connect"), group)
        show_toggle.setChecked(self.config.get("ui", "device_card_on_connect", True))
        show_toggle.toggled.connect(self.on_device_card_on_connect_toggle)
        layout.addWidget(show_toggle, 0, 0, 1, 2)

        layout.addWidget(QLabel(self.tr("Position"), group), 1, 0)
        self.popup_position_picker = QComboBox(group)
        self.popup_position_picker.addItems([
            self.tr("Bottom of screen"),
            self.tr("Top of screen"),
        ])
        position = self.config.get("ui", "connect_popup_position", "bottom")
        self.popup_position_picker.setCurrentIndex(self.popup_positions.index(position))
        self.popup_position_picker.currentIndexChanged[int].connect(self.on_popup_position_choose)
        layout.addWidget(self.popup_position_picker, 1, 1)

        layout.addWidget(QLabel(self.tr("Battery display"), group), 2, 0)
        self.popup_battery_picker = QComboBox(group)
        self.popup_battery_picker.addItems([
            self.tr("OpenFreebuds style (no product image)"),
            self.tr("HUAWEI style (like phone)"),
            self.tr("Dynamic Island (top edge)"),
        ])
        style = self.config.get("ui", "connect_popup_battery_style", "fork")
        if style not in self.popup_battery_styles:
            style = "fork"
        self.popup_battery_picker.setCurrentIndex(self.popup_battery_styles.index(style))
        self.popup_battery_picker.currentIndexChanged[int].connect(self.on_popup_battery_style_choose)
        layout.addWidget(self.popup_battery_picker, 2, 1)

        preview = QPushButton(self.tr("Preview connect popup"), group)
        preview.clicked.connect(self.on_device_card_preview)
        layout.addWidget(preview, 3, 0, 1, 2)

        self.verticalLayout.addWidget(group)
        self._update_position_availability()

    def _update_position_availability(self):
        # the Dynamic Island always hangs from the top edge, position makes no sense
        style = self.popup_battery_styles[self.popup_battery_picker.currentIndex()]
        self.popup_position_picker.setEnabled(style != "island")

    async def update_ui(self, event: OfbCoreEvent):
        if not event.kind_match(OfbEventKind.QT_SETTINGS_CHANGED):
            return

        with blocked_signals(self.autostart_toggle):
            if AUTOSTART_AVAILABLE:
                self.autostart_toggle.setChecked(is_run_at_boot())
            else:
                self.autostart_toggle.setChecked(False)
                self.autostart_toggle.setEnabled(False)

        with blocked_signals(self.background_toggle):
            if QSystemTrayIcon.isSystemTrayAvailable():
                self.background_toggle.setChecked(self.config.get("ui", "background", True))
            else:
                self.background_toggle.setChecked(False)
                self.background_toggle.setEnabled(False)

    @asyncSlot(bool)
    async def on_background_toggle(self, value: bool):
        self.config.set("ui", "background", value)
        self.config.save()

    @asyncSlot(bool)
    async def on_autostart_toggle(self, value: bool):
        await set_run_at_boot(value)

    @asyncSlot(bool)
    async def on_tray_eq_toggle(self, value: bool):
        self.config.set("ui", "tray_show_equalizer", value)
        self.config.save()
        await self.ofb.send_message(OfbEventKind.QT_SETTINGS_CHANGED)

    @asyncSlot(bool)
    async def on_tray_dc_toggle(self, value: bool):
        self.config.set("ui", "tray_show_dual_connect", value)
        self.config.save()
        await self.ofb.send_message(OfbEventKind.QT_SETTINGS_CHANGED)

    @asyncSlot(bool)
    async def on_low_battery_overlay_toggle(self, value: bool):
        self.config.set("ui", "low_battery_overlay", value)
        self.config.save()

    @asyncSlot(bool)
    async def on_battery_overlay_on_connect_toggle(self, value: bool):
        self.config.set("ui", "battery_overlay_on_connect", value)
        self.config.save()

    @asyncSlot()
    async def on_low_battery_overlay_test(self):
        await self.ctx.tray.show_low_battery_overlay_preview()

    @asyncSlot(bool)
    async def on_device_card_on_connect_toggle(self, value: bool):
        self.config.set("ui", "device_card_on_connect", value)
        self.config.save()

    @asyncSlot(int)
    async def on_popup_position_choose(self, index: int):
        self.config.set("ui", "connect_popup_position", self.popup_positions[index])
        self.config.save()
        self._update_island_availability()

    @asyncSlot(int)
    async def on_popup_battery_style_choose(self, index: int):
        self.config.set("ui", "connect_popup_battery_style", self.popup_battery_styles[index])
        self.config.save()
        self._update_position_availability()

    @asyncSlot()
    async def on_device_card_preview(self):
        await self.ctx.tray.show_device_card_preview()

    @asyncSlot(int)
    async def on_language_choose(self, index: int):
        self.config.set("ui", "language", self.available_locales[index])
        self.config.save()

    @asyncSlot(int)
    async def on_updater_policy_choose(self, index: int):
        self.config.set("updater", "mode", self.available_updater_policies[index])
        self.config.save()

    @asyncSlot(int)
    async def on_tray_color_choose(self, index: int):
        self.config.set("ui", "tray_icon_theme", self.available_icons[index])
        self.config.save()
        await self.ofb.send_message(OfbEventKind.QT_SETTINGS_CHANGED)

    @asyncSlot(int)
    async def on_tray_shortcut_choose(self, index: int):
        self.config.set("ui", "tray_shortcut", self.available_shortcuts[index])
        self.config.save()
