"""Wrong Key and Wrong Device Attack Simulations.

Attacker and security testing.
Demonstrates:
1. Attacker attempting to forge an HMAC using their own arbitrary secret key.
2. An update intended for one wallbox being redirected to a different wallbox.
"""

from __future__ import annotations

import copy
import secrets

from crypto.hmac_module import standard_hmac
from wallbox.protocol import serialize_package_for_mac


def create_wrong_key_attack(
    package: dict,
    attacker_key: bytes | None = None,
) -> dict:
    """Attacker signs a package (potentially containing modified firmware)
    using their own randomly generated secret key.
    
    Since the authentic wallbox verifies with the legitimate pre-shared key,
    the calculated HMAC will not match the attacker's forged MAC.
    """
    forged_package = copy.deepcopy(package)
    if attacker_key is None:
        attacker_key = secrets.token_bytes(32)

    canonical_bytes = serialize_package_for_mac(forged_package)
    forged_mac = standard_hmac(attacker_key, canonical_bytes)
    forged_package["hmac"] = forged_mac
    return forged_package


def create_wrong_device_attack(
    package: dict,
    wrong_device_id: str = "EV-WALLBOX-999",
) -> dict:
    """Simulate routing an update intended for Device A to Device B.
    
    The package retains valid HMAC for the intended device, but when delivered
    to the unintended wallbox, it is rejected during identity validation.
    """
    mismatched_package = copy.deepcopy(package)
    # The package target is left as the original device, or vice versa
    mismatched_package["device_id"] = wrong_device_id
    # Note: If attacker alters device_id, the canonical serialization HMAC also fails!
    return mismatched_package
