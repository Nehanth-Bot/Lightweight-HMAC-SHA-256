"""EV Wallbox Charger Simulator.

EV Wallbox simulator.
Implements the charger hardware simulation, firmware verification pipeline,
replay protection, and secure state transitions.
"""

from __future__ import annotations

import datetime
import hashlib
import hmac
from typing import Any

from crypto.hmac_module import verify_hmac
from .protocol import serialize_package_for_mac


class EVWallbox:
    """Simulates an Electric Vehicle AC/DC Wallbox Charging Station.
    
    Attributes:
        device_id: Unique hardware identifier (e.g., 'EV-WALLBOX-001')
        secret_key: 256-bit symmetric key provisioned securely during manufacturing
        current_version: Currently installed firmware version
        last_sequence: Highest update sequence number successfully processed
        max_current: Maximum allowable charging current rating
        status: Current hardware/operational status
        audit_log: Timestamped audit trail of all security and firmware events
    """

    def __init__(
        self,
        device_id: str = "EV-WALLBOX-001",
        secret_key: bytes = b"",
        initial_version: str = "1.0.0",
        initial_sequence: int = 14,
        max_current: str = "16A",
    ) -> None:
        self.device_id = device_id
        self.secret_key = secret_key
        self.current_version = initial_version
        self.last_sequence = initial_sequence
        self.max_current = max_current
        self.status = "ONLINE"
        self.audit_log: list[str] = []
        self._log(f"Wallbox {self.device_id} initialized with firmware v{self.current_version} (Seq: {self.last_sequence})")

    def _log(self, message: str) -> str:
        """Add a timestamped entry to the wallbox internal audit log."""
        timestamp = datetime.datetime.now().strftime("%H:%M:%S")
        entry = f"[{timestamp}] {message}"
        self.audit_log.append(entry)
        return entry

    def receive_update(self, package: dict[str, Any]) -> dict[str, Any]:
        """Receive an OTA firmware package and run the security verification pipeline.
        
        Pipeline:
        1. Device Identification Check
        2. Sequence Monotonicity (Anti-Replay) Check
        3. Cryptographic HMAC-SHA-256 Authentication & Integrity Check
        4. Payload Hash Cross-Verification
        5. Atomic Installation & State Transition
        """
        self._log("Firmware package received over OTA channel")

        # Extract package components
        target_device = package.get("device_id")
        incoming_seq = package.get("sequence")
        received_hmac = package.get("hmac", "")
        firmware_meta = package.get("firmware", {})
        payload_hex = package.get("payload_hex", "")
        new_version = firmware_meta.get("version", "unknown")

        # Step 1: Device Addressing Verification
        if target_device != self.device_id:
            self._log(f"❌ DEVICE ID MISMATCH: Packet intended for '{target_device}', this unit is '{self.device_id}'")
            self._log("✗ Update rejected: Wrong target device")
            self.status = "ONLINE"
            return {
                "success": False,
                "error_code": "WRONG_DEVICE",
                "message": f"Target device {target_device} != {self.device_id}",
                "log": list(self.audit_log),
            }

        # Step 2: Sequence Number / Replay Attack Verification
        if incoming_seq is None or incoming_seq <= self.last_sequence:
            self._log(f"❌ REPLAY ATTACK DETECTED: Incoming sequence {incoming_seq} <= last accepted sequence {self.last_sequence}")
            self._log("✗ Update rejected: Outdated or replayed sequence number")
            self.status = "ONLINE"
            return {
                "success": False,
                "error_code": "REPLAY_DETECTED",
                "message": f"Replay detected: Incoming sequence {incoming_seq} <= last accepted {self.last_sequence}",
                "log": list(self.audit_log),
            }

        # Step 3: HMAC Calculation & Verification
        self._log("Calculating expected HMAC-SHA-256 using shared secret key...")
        canonical_bytes = serialize_package_for_mac(package)
        is_valid_hmac = verify_hmac(self.secret_key, canonical_bytes, received_hmac)

        if not is_valid_hmac:
            self._log(f"❌ HMAC MISMATCH: Received MAC '{received_hmac[:16]}...' does not match calculated MAC")
            self._log("🚨 SECURITY ALERT: FIRMWARE TAMPERING OR WRONG KEY DETECTED")
            self._log("✗ Update rejected: Integrity/Authentication check failed")
            self.status = "ONLINE"
            return {
                "success": False,
                "error_code": "TAMPERING_OR_WRONG_KEY",
                "message": "HMAC verification failed: cryptographic signature invalid or payload altered",
                "log": list(self.audit_log),
            }

        # Step 4: Payload Digest Cross-Verification
        try:
            payload_bytes = bytes.fromhex(payload_hex)
        except ValueError:
            self._log("❌ MALFORMED PAYLOAD: Hex decode failure")
            self._log("✗ Update rejected")
            return {
                "success": False,
                "error_code": "MALFORMED_PAYLOAD",
                "message": "Hex payload invalid",
                "log": list(self.audit_log),
            }

        calc_payload_hash = hashlib.sha256(payload_bytes).hexdigest()
        expected_payload_hash = firmware_meta.get("payload_sha256", "")
        if not hmac.compare_digest(calc_payload_hash, expected_payload_hash):
            self._log("❌ PAYLOAD CHECKSUM MISMATCH with metadata descriptor")
            self._log("✗ Update rejected")
            return {
                "success": False,
                "error_code": "PAYLOAD_CHECKSUM_MISMATCH",
                "message": "Payload hash does not match metadata",
                "log": list(self.audit_log),
            }

        # Step 5: Successful Verification & Installation
        self._log("✓ Firmware authenticated: HMAC matches sender with valid shared key")
        self._log("✓ Firmware integrity verified: Payload bitstream unchanged")
        self._log(f"✓ Sequence number valid: {incoming_seq} > {self.last_sequence}")
        self._log("✓ Update approved for installation")
        self.status = "UPDATING"
        self._log(f"Installing firmware version {new_version}...")

        # Apply update
        self.current_version = new_version
        self.last_sequence = incoming_seq
        if "max_current" in firmware_meta:
            self.max_current = firmware_meta["max_current"]
        self.status = "ONLINE"
        self._log(f"✓ Installation complete! Running firmware v{self.current_version}")

        return {
            "success": True,
            "error_code": None,
            "message": f"Successfully updated to v{self.current_version}",
            "log": list(self.audit_log),
        }
