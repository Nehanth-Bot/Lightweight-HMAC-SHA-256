"""Attacks package for EV Wallbox Security System."""

from .tampering import tamper_firmware_payload
from .replay import create_replay_attack
from .wrong_key import create_wrong_key_attack, create_wrong_device_attack

__all__ = [
    "tamper_firmware_payload",
    "create_replay_attack",
    "create_wrong_key_attack",
    "create_wrong_device_attack",
]
