"""Security and Attack Simulation Test Suite.

Wallbox protocol and security testing.
Tests legitimate OTA updates and verifies resilience against:
1. Firmware payload tampering
2. Replay of previous firmware updates
3. Forged signatures using unauthorized keys
4. Mismatched device addressing
"""

from __future__ import annotations

import os
import secrets
import sys
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from crypto.sha256_module import generate_secret_key
from wallbox.charger import EVWallbox
from wallbox.protocol import EVCompanyServer
from attacks.tampering import tamper_firmware_payload
from attacks.replay import create_replay_attack
from attacks.wrong_key import create_wrong_key_attack, create_wrong_device_attack


class TestSecurityAndAttacks(unittest.TestCase):
    """Test suite validating wallbox defenses against attacks."""

    def setUp(self) -> None:
        self.device_id = "EV-WALLBOX-001"
        self.secret_key = generate_secret_key(32)
        self.server = EVCompanyServer()
        self.server.register_device(self.device_id, self.secret_key, initial_sequence=14)
        self.wallbox = EVWallbox(
            device_id=self.device_id,
            secret_key=self.secret_key,
            initial_version="1.0.0",
            initial_sequence=14,
        )

    def test_legitimate_update_succeeds(self) -> None:
        """Legitimate update with authentic key and sequence is accepted and installed."""
        package = self.server.create_update(
            device_id=self.device_id,
            version="2.0.0",
        )
        self.assertEqual(package["sequence"], 15)

        result = self.wallbox.receive_update(package)
        self.assertTrue(result["success"])
        self.assertIsNone(result["error_code"])
        self.assertEqual(self.wallbox.current_version, "2.0.0")
        self.assertEqual(self.wallbox.last_sequence, 15)
        self.assertEqual(self.wallbox.status, "ONLINE")

    def test_firmware_tampering_is_rejected(self) -> None:
        """Tampered firmware payload with unchanged HMAC is detected and rejected."""
        legitimate_pkg = self.server.create_update(
            device_id=self.device_id,
            version="2.0.0",
        )
        tampered_pkg = tamper_firmware_payload(
            legitimate_pkg,
            malicious_bytes=b"MALICIOUS CODE: OVERRIDE CURRENT LIMIT TO 100A",
        )

        result = self.wallbox.receive_update(tampered_pkg)
        self.assertFalse(result["success"])
        self.assertEqual(result["error_code"], "TAMPERING_OR_WRONG_KEY")
        # Ensure firmware version was not changed
        self.assertEqual(self.wallbox.current_version, "1.0.0")
        self.assertEqual(self.wallbox.last_sequence, 14)

    def test_replay_attack_is_rejected(self) -> None:
        """Replaying an older or already accepted sequence number is rejected."""
        # First process sequence 15
        pkg15 = self.server.create_update(
            device_id=self.device_id,
            version="2.0.0",
        )
        res1 = self.wallbox.receive_update(pkg15)
        self.assertTrue(res1["success"])
        self.assertEqual(self.wallbox.last_sequence, 15)

        # Attacker captures and replays sequence 15 packet
        replayed_pkg = create_replay_attack(pkg15)
        res2 = self.wallbox.receive_update(replayed_pkg)
        self.assertFalse(res2["success"])
        self.assertEqual(res2["error_code"], "REPLAY_DETECTED")
        self.assertIn("REPLAY", res2["message"].upper())

    def test_wrong_key_is_rejected(self) -> None:
        """Update package signed with an attacker's unauthorized key is rejected."""
        attacker_key = secrets.token_bytes(32)
        legitimate_pkg = self.server.create_update(
            device_id=self.device_id,
            version="2.0.0",
        )
        forged_pkg = create_wrong_key_attack(legitimate_pkg, attacker_key=attacker_key)

        result = self.wallbox.receive_update(forged_pkg)
        self.assertFalse(result["success"])
        self.assertEqual(result["error_code"], "TAMPERING_OR_WRONG_KEY")
        self.assertEqual(self.wallbox.current_version, "1.0.0")

    def test_wrong_device_is_rejected(self) -> None:
        """Update package targeted for another wallbox is rejected."""
        other_device_pkg = self.server.create_update(
            device_id=self.device_id,
            version="2.0.0",
        )
        # Deliver to a wallbox with device_id EV-WALLBOX-002
        other_wallbox = EVWallbox(
            device_id="EV-WALLBOX-002",
            secret_key=self.secret_key,
            initial_version="1.0.0",
            initial_sequence=14,
        )
        result = other_wallbox.receive_update(other_device_pkg)
        self.assertFalse(result["success"])
        self.assertEqual(result["error_code"], "WRONG_DEVICE")
        self.assertEqual(other_wallbox.current_version, "1.0.0")


if __name__ == "__main__":
    unittest.main()
