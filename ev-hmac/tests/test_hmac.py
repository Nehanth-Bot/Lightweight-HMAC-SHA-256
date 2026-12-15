"""Unit tests for SHA-256 and HMAC-SHA-256 modules.

Cryptography and HMAC tests.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from crypto.sha256_module import (
    demonstrate_avalanche,
    generate_secret_key,
    sha256_bytes,
    sha256_hex,
)
from crypto.hmac_module import (
    PrecomputedHMACSHA256,
    educational_hmac,
    educational_hmac_bytes,
    normalize_key,
    standard_hmac,
    standard_hmac_bytes,
    verify_hmac,
)


class TestHMACModule(unittest.TestCase):
    """Test suite for SHA-256, HMAC, and RFC 4231 test vectors."""

    def test_sha256_basic(self) -> None:
        """Test SHA-256 digest computation."""
        msg = b"Firmware Version 2.0"
        digest_bytes = sha256_bytes(msg)
        digest_hex = sha256_hex(msg)
        self.assertEqual(len(digest_bytes), 32)
        self.assertEqual(len(digest_hex), 64)
        self.assertEqual(digest_bytes.hex(), digest_hex)

    def test_avalanche_effect(self) -> None:
        """Demonstrate that minor message alterations flip approximately 50% of bits."""
        result = demonstrate_avalanche(
            b"Firmware Version 2.0",
            b"Firmware Version 2.1",
        )
        self.assertNotEqual(result["digest1_hex"], result["digest2_hex"])
        # In a 256-bit hash, avalanche should flip between 30% and 70% of bits
        self.assertGreater(result["percentage_flipped"], 30.0)
        self.assertLess(result["percentage_flipped"], 70.0)

    def test_generate_secret_key(self) -> None:
        """Test cryptographic key generation length and uniqueness."""
        key1 = generate_secret_key(32)
        key2 = generate_secret_key(32)
        self.assertEqual(len(key1), 32)
        self.assertEqual(len(key2), 32)
        self.assertNotEqual(key1, key2)

    def test_key_normalization(self) -> None:
        """Test that keys <= 64 bytes are right-zero-padded and > 64 bytes are hashed first."""
        # Short key
        short_key = b"short"
        norm_short = normalize_key(short_key, 64)
        self.assertEqual(len(norm_short), 64)
        self.assertTrue(norm_short.startswith(b"short"))
        self.assertEqual(norm_short[5:], b"\x00" * 59)

        # Long key (> 64 bytes)
        long_key = b"A" * 100
        norm_long = normalize_key(long_key, 64)
        self.assertEqual(len(norm_long), 64)
        expected_hash = sha256_bytes(long_key)
        self.assertEqual(norm_long[:32], expected_hash)
        self.assertEqual(norm_long[32:], b"\x00" * 32)

    def test_rfc4231_vectors(self) -> None:
        """Verify compliance with IETF RFC 4231 official HMAC-SHA-256 test vectors."""
        test_vectors = [
            # Case 1
            (
                b"\x0b" * 20,
                b"Hi There",
                "b0344c61d8db38535ca8afceaf0bf12b881dc200c9833da726e9376c2e32cff7",
            ),
            # Case 2
            (
                b"Jefe",
                b"what do ya want for nothing?",
                "5bdcc146bf60754e6a042426089575c75a003f089d2739839dec58b964ec3843",
            ),
            # Case 3
            (
                b"\xaa" * 20,
                b"\xdd" * 50,
                "773ea91e36800e46854db8ebd09181a72959098b3ef8c122d9635514ced565fe",
            ),
            # Case 6: Key larger than block size (131 bytes > 64)
            (
                b"\xaa" * 131,
                b"Test Using Larger Than Block-Size Key - Hash Key First",
                "60e431591ee0b67f0d8a26aacbf5b77f8e0bc6213728c5140546040f0ee37f54",
            ),
        ]

        for key, msg, expected_hex in test_vectors:
            with self.subTest(msg=msg):
                std_hex = standard_hmac(key, msg)
                edu_hex = educational_hmac(key, msg)
                pre_hex = PrecomputedHMACSHA256(key).hexdigest(msg)

                self.assertEqual(std_hex, expected_hex)
                self.assertEqual(edu_hex, expected_hex)
                self.assertEqual(pre_hex, expected_hex)

    def test_educational_and_standard_equivalence(self) -> None:
        """Test equivalence between educational and standard HMAC across variable lengths."""
        key = b"wallbox-secure-key"
        for size in [0, 1, 15, 64, 128, 1024]:
            msg = b"X" * size
            std_bytes = standard_hmac_bytes(key, msg)
            edu_bytes = educational_hmac_bytes(key, msg)
            self.assertEqual(std_bytes, edu_bytes)

    def test_verify_hmac(self) -> None:
        """Test constant-time verification logic."""
        key = b"test-key"
        msg = b"Firmware payload 1.0"
        mac = standard_hmac(key, msg)

        # Valid MAC
        self.assertTrue(verify_hmac(key, msg, mac))
        # Tampered message
        self.assertFalse(verify_hmac(key, b"Firmware payload 2.0", mac))
        # Wrong key
        self.assertFalse(verify_hmac(b"different-key", msg, mac))
        # Corrupted MAC string
        corrupted_mac = "0" + mac[1:]
        self.assertFalse(verify_hmac(key, msg, corrupted_mac))


if __name__ == "__main__":
    unittest.main()
