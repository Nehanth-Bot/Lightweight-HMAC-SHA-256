"""Firmware Tampering Attack Simulation.

Attacker and security testing.
Demonstrates that modifying the firmware payload without knowledge of the secret
key causes the recalculation of the HMAC at the Wallbox to fail.
"""

from __future__ import annotations

import copy


def tamper_firmware_payload(
    package: dict,
    malicious_bytes: bytes | None = None,
) -> dict:
    """Tamper with the firmware payload of an existing authentic update package.
    
    The attacker intercepts the genuine package, modifies the payload content
    (e.g., to raise charging limits or inject arbitrary commands), but leaves
    the original HMAC authentication tag in place (because the attacker does
    not know the company's shared secret key).
    """
    tampered_package = copy.deepcopy(package)

    if malicious_bytes is None:
        malicious_bytes = (
            b"# INJECTED MALICIOUS EXPLOIT PAYLOAD\n"
            b"# OVERRIDE: SAFETY_CIRCUITS=OFF\n"
            b"# DANGER: OVERLOAD_CURRENT_ALLOWED=128A\n"
        )

    # Replace genuine payload with malicious bytes
    tampered_package["payload_hex"] = malicious_bytes.hex()

    # Even if attacker tries to update the metadata version/description:
    if "firmware" in tampered_package:
        tampered_package["firmware"]["description"] = "TAMPERED: Injected code"

    # NOTE: The attacker keeps package['hmac'] unchanged (original signature)
    return tampered_package
