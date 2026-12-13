def reverse_dict(obj: dict):
    res = {}
    for a in obj:
        res[obj[a]] = a
    return res


def clean_bt_address(address) -> str:
    """
    Bluetooth address in the plain `aa:bb:cc:dd:ee:ff` form.

    WinRT sometimes reports raw names wrapped in braces ("{...}") and older
    OpenFreebuds configs stored them with parentheses, which makes socket
    connects fail with a generic driver startup error.
    """
    if address is None:
        return ""
    value = str(address).strip()
    while len(value) >= 2 and value[0] in "({[" and value[-1] in ")}]":
        value = value[1:-1].strip()
    return value
