"""OTA firmware authentication flow for the EV wallbox prototype."""

from __future__ import annotations

import hmac

from .crypto import standard_hmac_sha256


def create_firmware_tag(secret_key: bytes, firmware: bytes) -> bytes:
    """Create the tag sent with an OTA firmware image."""
    return standard_hmac_sha256(secret_key, firmware)


def verify_firmware(
    secret_key: bytes,
    firmware: bytes,
    received_tag: bytes,
) -> bool:
    """Verify firmware integrity and authentication using constant-time comparison."""
    calculated_tag = create_firmware_tag(secret_key, firmware)
    return hmac.compare_digest(calculated_tag, received_tag)
