from openfreebuds.driver.huawei.driver.generic import OfbDriverHuaweiGeneric
from openfreebuds.driver.huawei.handler import *


class OfbDriverHuaweiPro2(OfbDriverHuaweiGeneric):
    """
    HUAWEI FreeBuds Pro 2
    """
    def __init__(self, address):
        super().__init__(address)
        self._spp_service_port = 1
        self.handlers = [
            OfbHuaweiInfoHandler(),
            OfbHuaweiStateInEarHandler(),
            OfbHuaweiBatteryHandler(),
            # HUAWEI Audio Connect config for ZAA7 (Nemo, T0006) reports:
            # isSupportAncLevel / isSupportAiLevel / isSupportSubHumanVoice
            OfbHuaweiAncHandler(w_cancel_lvl=True, w_cancel_dynamic=True, w_voice_boost=True),
            OfbHuaweiActionLongTapSplitHandler(w_right=True),
            OfbHuaweiActionSwipeGestureHandler(),
            OfbHuaweiConfigAutoPauseHandler(),
            OfnHuaweiSoundQualityPreferenceHandler(),
            # soundQuality.isSupportEqCustom = true in Huawei's own config.
            # Extended presets (eqextend/config_zaa7.json) have exactly the values
            # already hardcoded in FAKE_BUILT_IN_PRESETS: classics (=Symphony) and hifi.
            OfbHuaweiEqualizerPresetHandler(w_presets={
                1: "default",
                2: "hardbass",
                3: "treble",
                9: "voice",
            }, w_custom=True, w_fake_built_in=True),
            # soundQuality.isSupportGameLow = true
            OfbHuaweiLowLatencyPreferenceHandler(),
            OfbHuaweiDualConnectHandler(),
            OfbHuaweiVoiceLanguageHandler(),
        ]
