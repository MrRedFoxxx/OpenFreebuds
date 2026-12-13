"""
Discovery of nearby unpaired earbuds — removed.

This module used to poll WinRT for unpaired Bluetooth devices and fed the
"pair a new device" card. It was dropped on purpose: scanning plus Windows
pairing takes 15-30 seconds, which made the fork feel sluggish, and the phone's
fast popup is only possible because Android's stack hands the system the device
for free.

OpenFreebuds now behaves like the upstream app: the card appears when a device
this app already knows connects, and pairing is done once through Windows
Settings -> Bluetooth & devices -> Add device.

Kept as a placeholder only to document why the feature is gone; nothing imports
this module.
"""
