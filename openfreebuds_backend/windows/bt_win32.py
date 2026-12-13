import asyncio
import logging
import os
import subprocess

# noinspection PyUnresolvedReferences,PyPackageRequirements
from winsdk.windows.devices.bluetooth import BluetoothDevice
# noinspection PyUnresolvedReferences,PyPackageRequirements
from winsdk.windows.devices.enumeration import DeviceInformation, DeviceInformationKind
# noinspection PyUnresolvedReferences,PyPackageRequirements
from winsdk.windows.networking import HostName

from openfreebuds_backend.exception import OfbBackendDependencyMissingError

extra_tools_url = "https://bluetoothinstaller.com/bluetooth-command-line-tools/BluetoothCLTools-1.2.0.56.exe"


def _tools_dir() -> str:
    """
    Folder with btcom.exe from Bluetooth Command Line Tools.

    The portable build cannot rely on the system-wide install, so it is also
    looked up in the per-user application data folder (see README of the fork).
    """
    candidates = [
        os.path.join(os.environ.get("LOCALAPPDATA", ""), "openfreebuds", "tools", "bin"),
        "C:\\Program Files (x86)\\Bluetooth Command Line Tools\\bin",
        "C:\\Program Files\\Bluetooth Command Line Tools\\bin",
    ]
    for path in candidates:
        if path and os.path.isdir(path):
            return path
    return candidates[0]
log = logging.getLogger("OfbWindowsBackend")

no_console = subprocess.STARTUPINFO()
no_console.dwFlags |= subprocess.STARTF_USESHOWWINDOW


async def bt_is_connected(address):
    address = _clean_address(address)
    try:
        host_name = HostName(address)
        bt_device = await BluetoothDevice.from_host_name_async(host_name)
        return bt_device.connection_status
    except OSError:
        log.info("Got OSError, looks like Bluetooth isn't available")
        return False


async def bt_connect(address):
    address = _clean_address(address)
    tools_dir = _tools_dir()
    if not os.path.isdir(tools_dir):
        raise OfbBackendDependencyMissingError("Bluetooth Command Line Tools required", extra_tools_url)

    base_args = [tools_dir + "\\btcom.exe", "-b\"{}\"".format(address)]

    try:
        await _run_commands([
            base_args + ["-r", "-s111e"],
            base_args + ["-r", "-s110b"]
        ])
        await _run_commands([
            base_args + ["-c", "-s111e"],
            base_args + ["-c", "-s110b"]
        ])
        return True
    except subprocess.CalledProcessError:
        log.exception("Can't connect device")
        return False


async def bt_disconnect(address):
    address = _clean_address(address)
    tools_dir = _tools_dir()
    if not os.path.isdir(tools_dir):
        raise OfbBackendDependencyMissingError("Bluetooth Command Line Tools required", extra_tools_url)

    base_args = [tools_dir + "\\btcom.exe", "-b\"{}\"".format(address)]

    try:
        await _run_commands([
            base_args + ["-r", "-s111e"],
            base_args + ["-r", "-s110b"]
        ])
        await asyncio.sleep(1)
        return True
    except subprocess.CalledProcessError:
        log.exception("Can't disconnect device")
        return False


async def bt_list_devices():
    out = []
    try:
        selector = BluetoothDevice.get_device_selector_from_pairing_state(True)
        devices = await DeviceInformation.find_all_async(selector, [], DeviceInformationKind.DEVICE)
    except OSError:
        return []

    for a in devices:
        try:
            bt_device = await BluetoothDevice.from_id_async(a.id)
            # WinRT returns None for devices that disappeared between enumeration
            # and lookup, and raises for some virtual adapters
            if bt_device is None:
                continue
            out.append({
                "name": bt_device.name or "",
                "address": _raw_address(bt_device),
                "connected": bt_device.connection_status
            })
        except (OSError, AttributeError):
            pass

    return out


def _raw_address(bt_device) -> str:
    """Bluetooth address from a BluetoothDevice, without the WinRT braces."""
    try:
        raw = bt_device.host_name.raw_name
    except (AttributeError, OSError):
        return ""
    return raw[1:-1] if raw.startswith("{") else raw


def _clean_address(address) -> str:
    value = str(address or "").strip()
    while len(value) >= 2 and value[0] in "({[" and value[-1] in ")}]":
        value = value[1:-1].strip()
    return value


async def _run_commands(commands):
    await asyncio.gather(
        *[asyncio.create_subprocess_exec(*cmd, startupinfo=no_console) for cmd in commands]
    )
