"""OTA Communication Protocol and EV Company Server Simulation.

EV Wallbox simulator.
"""

from __future__ import annotations

import json
import time
from typing import Optional

from crypto.hmac_module import standard_hmac, educational_hmac
from crypto.sha256_module import sha256_hex
from .firmware import FirmwareMetadata, create_firmware_payload


def serialize_package_for_mac(package_dict: dict) -> bytes:
    """Serialize package fields into canonical deterministic JSON bytes for HMAC calculation.
    
    Excludes the 'hmac' tag itself so that HMAC is calculated over:
    - firmware metadata
    - payload_hex
    - sequence number
    - target device_id
    - timestamp
    """
    fields_to_sign = {
        "firmware": package_dict.get("firmware"),
        "payload_hex": package_dict.get("payload_hex"),
        "sequence": package_dict.get("sequence"),
        "device_id": package_dict.get("device_id"),
        "timestamp": package_dict.get("timestamp"),
    }
    return json.dumps(fields_to_sign, sort_keys=True).encode("utf-8")


class EVCompanyServer:
    """Simulates the EV Company's Central Update & Security Server.
    
    Maintains:
    - Device registry and corresponding pre-shared secret keys.
    - Strictly monotonic sequence counters per device to prevent replay.
    """

    def __init__(self) -> None:
        self.device_keys: dict[str, bytes] = {}
        self.device_sequence_counters: dict[str, int] = {}

    def register_device(self, device_id: str, secret_key: bytes, initial_sequence: int = 0) -> None:
        """Register an EV Wallbox with its shared secret key and baseline sequence."""
        self.device_keys[device_id] = secret_key
        self.device_sequence_counters[device_id] = initial_sequence

    def create_update(
        self,
        device_id: str,
        version: str = "2.0.0",
        payload_bytes: Optional[bytes] = None,
        max_current: str = "16A",
        is_malicious: bool = False,
        custom_sequence: Optional[int] = None,
        override_key: Optional[bytes] = None,
        use_educational_hmac: bool = False,
    ) -> dict:
        """Create a complete OTA update package with authentic HMAC tag.
        
        Steps:
        1. Create firmware metadata and binary payload.
        2. Assign monotonic sequence number to defend against replay attacks.
        3. Canonically serialize the package contents.
        4. Calculate HMAC-SHA-256 using the device's shared secret key.
        5. Package payload, metadata, sequence, and HMAC together.
        """
        if device_id not in self.device_keys and override_key is None:
            raise ValueError(f"Unknown device: {device_id}")

        key = override_key if override_key is not None else self.device_keys[device_id]

        if payload_bytes is None:
            metadata, payload_bytes = create_firmware_payload(
                version=version,
                device_id=device_id,
                max_current=max_current,
                is_malicious=is_malicious,
            )
        else:
            payload_hash = sha256_hex(payload_bytes)
            metadata = FirmwareMetadata(
                version=version,
                device=device_id,
                release="2026-10-16",
                filename=f"firmware_v{version}.bin",
                payload_sha256=payload_hash,
                size_bytes=len(payload_bytes),
                max_current=max_current,
            )

        if custom_sequence is not None:
            sequence = custom_sequence
        else:
            self.device_sequence_counters[device_id] = self.device_sequence_counters.get(device_id, 0) + 1
            sequence = self.device_sequence_counters[device_id]

        timestamp = int(time.time())

        package = {
            "firmware": metadata.to_dict(),
            "payload_hex": payload_bytes.hex(),
            "sequence": sequence,
            "device_id": device_id,
            "timestamp": timestamp,
        }

        canonical_bytes = serialize_package_for_mac(package)
        if use_educational_hmac:
            mac_tag = educational_hmac(key, canonical_bytes)
        else:
            mac_tag = standard_hmac(key, canonical_bytes)

        package["hmac"] = mac_tag
        return package
