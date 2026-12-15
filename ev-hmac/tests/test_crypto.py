import unittest

from ev_hmac.crypto import (
    PrecomputedHMACSHA256,
    educational_hmac_sha256,
    modular_inverse,
    standard_hmac_sha256,
)
from ev_hmac.ota import create_firmware_tag, verify_firmware


class HMACTests(unittest.TestCase):
    def test_rfc4231_vectors(self) -> None:
        vectors = [
            (b"\x0b" * 20, b"Hi There",
             "b0344c61d8db38535ca8afceaf0bf12b881dc200c9833da726e9376c2e32cff7"),
            (b"\xaa" * 131, b"Test Using Larger Than Block-Size Key - Hash Key First",
             "60e431591ee0b67f0d8a26aacbf5b77f8e0bc6213728c5140546040f0ee37f54"),
        ]
        for key, message, expected in vectors:
            for implementation in (standard_hmac_sha256, educational_hmac_sha256,
                                   lambda k, m: PrecomputedHMACSHA256(k).digest(m)):
                with self.subTest(key_length=len(key), implementation=implementation):
                    self.assertEqual(implementation(key, message).hex(), expected)

    def test_key_and_message_boundaries(self) -> None:
        for key_size in (0, 1, 32, 63, 64, 65, 131):
            key = bytes(range(key_size))
            cached = PrecomputedHMACSHA256(key)
            for message_size in (0, 1, 55, 56, 63, 64, 65, 1024):
                message = b"\x00\xff" * message_size
                message = message[:message_size]
                with self.subTest(key_size=key_size, message_size=message_size):
                    expected = standard_hmac_sha256(key, message)
                    self.assertEqual(educational_hmac_sha256(key, message), expected)
                    self.assertEqual(cached.digest(message), expected)
                    self.assertEqual(cached.digest(message), expected)

    def test_valid_firmware_is_accepted(self) -> None:
        key, firmware = b"shared key", b"firmware"
        self.assertTrue(verify_firmware(key, firmware, create_firmware_tag(key, firmware)))

    def test_wrong_key_is_rejected(self) -> None:
        tag = create_firmware_tag(b"correct key", b"firmware")
        self.assertFalse(verify_firmware(b"wrong key", b"firmware", tag))

    def test_altered_and_incomplete_tags_are_rejected(self) -> None:
        key, firmware = b"shared key", b"firmware"
        tag = create_firmware_tag(key, firmware)
        for invalid in (b"", tag[:-1], tag + b"\x00", bytes([tag[0] ^ 1]) + tag[1:]):
            with self.subTest(tag=invalid):
                self.assertFalse(verify_firmware(key, firmware, invalid))

    def test_precomputed_matches_standard(self) -> None:
        key = b"shared wallbox key"
        message = b"firmware image"
        self.assertEqual(
            PrecomputedHMACSHA256(key).digest(message),
            standard_hmac_sha256(key, message),
        )

    def test_tampered_firmware_is_rejected(self) -> None:
        key = b"shared wallbox key"
        firmware = b"version=1.0|max_current=16A"
        tag = create_firmware_tag(key, firmware)
        tampered = firmware.replace(b"16A", b"32A")
        self.assertFalse(verify_firmware(key, tampered, tag))

    def test_modular_inverse(self) -> None:
        inverse = modular_inverse(17, 3120)
        self.assertEqual((17 * inverse) % 3120, 1)


if __name__ == "__main__":
    unittest.main()
