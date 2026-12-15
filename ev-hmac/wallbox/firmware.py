"""Firmware metadata and package handling for EV Wallbox.

EV Wallbox simulator.
"""

from __future__ import annotations

import hashlib
import json
import os
from dataclasses import asdict, dataclass
from typing import Optional


@dataclass
class FirmwareMetadata:
    """Metadata describing an EV Wallbox firmware update."""
    version: str
    device: str
    release: str
    filename: str
    payload_sha256: str
    size_bytes: int
    max_current: str = "16A"
    description: str = "EV Wallbox Controller Firmware"

    def to_dict(self) -> dict:
        return asdict(self)

    def to_canonical_json(self) -> bytes:
        """Deterministic canonical JSON serialization for signing and hashing."""
        return json.dumps(self.to_dict(), sort_keys=True).encode("utf-8")


def create_firmware_payload(
    version: str = "2.0.0",
    device_id: str = "EV-WALLBOX-001",
    max_current: str = "16A",
    is_malicious: bool = False,
) -> tuple[FirmwareMetadata, bytes]:
    """Generate sample firmware binary payload and associated metadata."""
    if is_malicious:
        binary_data = (
            f"# MALICIOUS EV WALLBOX FIRMWARE {version}\n"
            f"# OVERRIDE: SAFETY_LIMITS=DISABLED\n"
            f"# INJECTED: MAX_CHARGING_CURRENT=64A\n"
            f"# EXPLOIT: BYPASS_THERMAL_SHUTDOWN=1\n"
        ).encode("utf-8")
        max_current = "64A_UNSAFE"
        desc = "CRITICAL: Malicious firmware injection"
    else:
        binary_data = (
            f"# EV WALLBOX FIRMWARE {version}\n"
            f"# TARGET_DEVICE: {device_id}\n"
            f"# PARAMETER: MAX_CURRENT={max_current}\n"
            f"# SAFETY: OVERCURRENT_PROTECTION=ENABLED\n"
            f"# THERMAL: MONITORING_ACTIVE=TRUE\n"
        ).encode("utf-8")
        desc = f"Official production firmware {version} for {device_id}"

    payload_hash = hashlib.sha256(binary_data).hexdigest()
    metadata = FirmwareMetadata(
        version=version,
        device=device_id,
        release="2026-10-16",
        filename=f"firmware_v{version}{'_malicious' if is_malicious else ''}.bin",
        payload_sha256=payload_hash,
        size_bytes=len(binary_data),
        max_current=max_current,
        description=desc,
    )
    return metadata, binary_data


def save_firmware_to_file(directory: str, filename: str, content: bytes) -> str:
    """Save firmware binary to disk."""
    os.makedirs(directory, exist_ok=True)
    filepath = os.path.join(directory, filename)
    with open(filepath, "wb") as f:
        f.write(content)
    return filepath
