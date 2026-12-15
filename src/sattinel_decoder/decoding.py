"""Decoding with satnogs-decoders. Field names and values pass through unchanged."""

import math
import pkgutil
from importlib.metadata import version
from typing import Any

from satnogsdecoders import decoder as _decoder_package

LIBRARY_VERSION = version("satnogs-decoders")


def _find_decoders() -> dict[str, Any]:
    """Map each decoder module the library ships to its decoder class.

    The caller's decoder name is only ever looked up in this map, never
    used to reach anything else in the library.
    """
    decoders: dict[str, Any] = {}
    for module in pkgutil.iter_modules(_decoder_package.__path__):
        if module.name.startswith("_"):
            continue
        # The library registers each class under this name.
        class_name = module.name.capitalize().replace("_", "")
        decoder_class = getattr(_decoder_package, class_name, None)
        if isinstance(decoder_class, type):
            decoders[module.name] = decoder_class
    return decoders


DECODERS = _find_decoders()


def _json_can_carry(value: object) -> bool:
    if value is None or isinstance(value, (bool, int)):
        return True
    if isinstance(value, str):
        try:
            value.encode("utf-8")
        except UnicodeEncodeError:
            return False
        return True
    if isinstance(value, float):
        return math.isfinite(value)
    if isinstance(value, list):
        return all(_json_can_carry(item) for item in value)
    return False


def decode(decoder_name: str, frame: bytes) -> tuple[dict[str, Any], list[str]]:
    """Decode one frame into fields, exactly as the library's get_fields gives them.

    A value that JSON cannot carry (such as a float that is not a number or
    is infinite) is sent as None, and its field name is returned in the
    second list, in field order. Every other value is left as it is.

    Raises whatever the library raises when the frame cannot be decoded.
    """
    struct = DECODERS[decoder_name].from_bytes(frame)
    fields: dict[str, Any] = _decoder_package.get_fields(struct, empty=False)
    not_json = [name for name, value in fields.items() if not _json_can_carry(value)]
    for name in not_json:
        fields[name] = None
    return fields, not_json
