from openfreebuds.driver.huawei.driver.generic import OfbDriverHuaweiGeneric
from openfreebuds.driver.huawei.handler import *


class OfbDriverHuaweiPro5(OfbDriverHuaweiGeneric):
    def __init__(self, address):
        super().__init__(address)
        self._spp_service_port = 1
        self.handlers = [
            OfbHuaweiInfoHandler(),
            OfbHuaweiAncHandler(w_cancel_lvl=True, w_cancel_dynamic=True, w_voice_boost=True),
            OfbHuaweiBatteryHandler(),
            OfnHuaweiSoundQualityPreferenceHandler(),
            # one handler for both built-in presets and custom modes: registering
            # two handlers on the same command made the second one win and showed
            # raw ids ("preset_5", "preset_13") instead of labels
            # preset ids per HUAWEI Audio assets (config_ZAAV.json, eqModes):
            # 2 - Bass, 5 - Balanced, 9 - Voice, 201 - Classical / Hi-Fi Live
            OfbHuaweiEqualizerPresetHandler(w_presets={
                2: "hardbass",
                5: "default",
                9: "voices",
                201: "classical",
            }, w_custom=True),
            OfbHuaweiConfigAutoPauseHandler(),
            OfbHuaweiDualConnectHandler(),
            OfbHuaweiStateInEarHandler(),
            OfbHuaweiVoiceLanguageHandler(),
            OfbHuaweiActionDoubleTapHandler(),
            OfbHuaweiActionTripleTapHandler(),
            OfbHuaweiActionPinchHandler(),
            # the left/right "AI key" of Pro 5 offers wake-agent (0) and
            # short-audio (15) on top of the noise control cycle (10)
            OfbHuaweiActionLongTapSplitHandler(w_right=True, extra_actions={
                0: "tap_action_assistant",
                15: "tap_action_short_audio",
            }),
            OfbHuaweiActionSwipeGestureHandler(),
            OfbHuaweiLowLatencyPreferenceHandler(),
        ]
