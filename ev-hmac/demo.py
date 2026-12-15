"""Small demonstration of HMAC verification for an OTA update."""

from __future__ import annotations

import secrets
import hashlib
import hmac

from ev_hmac.crypto import (
    PrecomputedHMACSHA256,
    educational_hmac_sha256,
    modular_inverse,
)
from ev_hmac.ota import create_firmware_tag, verify_firmware


def main() -> None:
    first = hashlib.sha256(b"Firmware Version 2.0").digest()
    second = hashlib.sha256(b"Firmware Version 2.1").digest()
    print("SHA-256 of Version 2.0:", first.hex())
    print("SHA-256 of Version 2.1:", second.hex())
    changed_bits = sum(bin(a ^ b).count("1") for a, b in zip(first, second))
    print("Changed digest bits:", changed_bits, "of 256")

    key = secrets.token_bytes(32)
    print("Generated a shared 256-bit secret key (not displayed).")
    firmware = b"EV_WALLBOX_FW|version=1.0.0|max_current=16A"
    tag = create_firmware_tag(key, firmware)
    print("Authentication tag:", tag.hex())
    print("Educational matches standard:", hmac.compare_digest(
        educational_hmac_sha256(key, firmware), tag
    ))

    print("Valid firmware accepted:", verify_firmware(key, firmware, tag))

    tampered = firmware.replace(b"max_current=16A", b"max_current=32A")
    print("Tampered firmware accepted:", verify_firmware(key, tampered, tag))
    wrong_key = bytes([key[0] ^ 1]) + key[1:]
    altered_tag = bytes([tag[0] ^ 1]) + tag[1:]
    print("Wrong key accepted:", verify_firmware(wrong_key, firmware, tag))
    print("Altered tag accepted:", verify_firmware(key, firmware, altered_tag))

    optimized_tag = PrecomputedHMACSHA256(key).digest(firmware)
    print("Precomputed matches standard:", hmac.compare_digest(optimized_tag, tag))

    inverse = modular_inverse(17, 3120)
    print("EEA check:", (17 * inverse) % 3120)


if __name__ == "__main__":
    main()
