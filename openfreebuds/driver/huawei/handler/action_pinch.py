from openfreebuds.driver.huawei.constants import CMD_PINCH_READ, CMD_PINCH_WRITE
from openfreebuds.driver.huawei.driver.generic import OfbDriverHandlerHuawei
from openfreebuds.driver.huawei.package import HuaweiSppPackage
from openfreebuds.utils.logger import create_logger

log = create_logger("OfbHuaweiActionPinchHandler")

# Action codes used by the pinch gestures on FreeBuds Pro 5 (verified against
# HUAWEI Audio assets/touchsetting/config_zaav.json and a live device read)
_COMMON_ACTIONS = {
    -1: "tap_action_off",
    0: "tap_action_answer",
    1: "tap_action_reject",
    2: "tap_action_pause",
    3: "tap_action_prev",
    4: "tap_action_next",
    5: "tap_action_assistant",
    6: "tap_action_switch_anc",
}

_TAP_OPTIONS = "tap_action_pause,tap_action_next,tap_action_prev,tap_action_off"
_TAP_CALL_OPTIONS = "tap_action_answer,tap_action_reject,tap_action_off"
_HOLD_OPTIONS = "tap_action_switch_anc,tap_action_assistant,tap_action_off"

# (property suffix, gesture id, scene id, options, single value)
_COMBOS = [
    ("pinch_once", 0, 2, _TAP_OPTIONS, True),
    ("pinch_twice", 1, 2, _TAP_OPTIONS, True),
    ("pinch_three", 2, 2, _TAP_OPTIONS, True),
    ("pinch_in_call_once", 0, 1, _TAP_CALL_OPTIONS, True),
    ("pinch_in_call_twice", 1, 1, _TAP_CALL_OPTIONS, True),
]

HOLD_GESTURE = 3
HOLD_SCENE = 0


class OfbHuaweiActionPinchHandler(OfbDriverHandlerHuawei):
    """
    Pinch (light press) gestures of FreeBuds Pro 5.

    Protocol, byte 0x2B:
      - read:  0x2B 0x93 with TLV (1=gesture, 2=scene)
      - write: 0x2B 0x92 with TLV (1=gesture, 2=scene, 3=left action, 4=right action)

    Gestures: 0 - press once, 1 - press twice, 2 - press three times,
    3 - press and hold.
    Scenes: 1 - during a call, 2 - outside a call, 0 - scene-less (hold).
    """

    handler_id = "gesture_pinch"
    commands = [CMD_PINCH_READ, CMD_PINCH_WRITE]

    properties = [
        ("action", "pinch_once"),
        ("action", "pinch_twice"),
        ("action", "pinch_three"),
        ("action", "pinch_in_call_once"),
        ("action", "pinch_in_call_twice"),
        ("action", "pinch_hold_left"),
        ("action", "pinch_hold_right"),
    ]

    async def on_init(self):
        for suffix, gesture, scene, options, single in _COMBOS:
            resp = await self.driver.send_package(
                HuaweiSppPackage.change_rq(CMD_PINCH_READ, [(1, gesture), (2, scene)])
            )
            await self._parse(resp, suffix, options=options, single=single)

        resp = await self.driver.send_package(
            HuaweiSppPackage.change_rq(CMD_PINCH_READ, [(1, HOLD_GESTURE), (2, HOLD_SCENE)])
        )
        await self._parse(resp, "pinch_hold", left_prop="pinch_hold_left",
                          right_prop="pinch_hold_right", options=_HOLD_OPTIONS)

    async def _parse(self, package: HuaweiSppPackage, suffix: str,
                     left_prop: str = None, right_prop: str = None,
                     options: str = None, single: bool = False):
        if package is None or package.command_id != CMD_PINCH_READ:
            return

        left = package.find_param(3)
        right = package.find_param(4)
        if single:
            # press once/twice/three times: one action, applied to both earbuds
            if len(left) == 1:
                value = int.from_bytes(left, byteorder="big", signed=True)
                await self.driver.put_property("action", suffix,
                                               _COMMON_ACTIONS.get(value, value))
            await self.driver.put_property("action", f"{suffix}_options", options)
            return

        # press and hold: separate action per earbud
        for prop, raw in ((left_prop, left), (right_prop, right)):
            if prop is not None and len(raw) == 1:
                value = int.from_bytes(raw, byteorder="big", signed=True)
                await self.driver.put_property("action", prop,
                                               _COMMON_ACTIONS.get(value, value))
        await self.driver.put_property("action", f"{suffix}_options", options)

    async def set_property(self, group: str, prop: str, value):
        if prop.startswith("pinch_hold_"):
            if prop.endswith("_left"):
                p_type = 3
            elif prop.endswith("_right"):
                p_type = 4
            else:
                return
            code = _require_code(value, _HOLD_OPTIONS)
            pkg = HuaweiSppPackage.change_rq(CMD_PINCH_WRITE, [
                (1, HOLD_GESTURE),
                (2, HOLD_SCENE),
                (p_type, code),
            ])
            await self.driver.send_package(pkg)
            await self.driver.put_property(group, prop, value)
            return

        for suffix, gesture, scene, options, _ in _COMBOS:
            if prop != suffix:
                continue
            code = _require_code(value, options)
            pkg = HuaweiSppPackage.change_rq(CMD_PINCH_WRITE, [
                (1, gesture),
                (2, scene),
                (3, code),
                (4, code),
            ])
            await self.driver.send_package(pkg)
            await self.driver.put_property(group, prop, value)
            return


def _require_code(value: str, options: str) -> int:
    for code, name in _COMMON_ACTIONS.items():
        if name == value:
            if value not in options.split(","):
                raise ValueError(f"Action {value} is not available for pinch hold")
            return code
    raise ValueError(f"Unknown action {value}")
