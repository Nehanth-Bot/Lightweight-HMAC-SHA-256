"""Unit tests for Extended Euclidean Algorithm (EEA) and Modular Inversion.

Extended Euclidean Algorithm tests.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from crypto.eea_module import (
    EEAPrecomputationLayer,
    extended_gcd,
    gcd,
    mod_inverse,
)


class TestEEAModule(unittest.TestCase):
    """Test suite for Euclidean algorithms, modular inverse, and precomputation."""

    def test_basic_gcd(self) -> None:
        """Test standard GCD calculation."""
        self.assertEqual(gcd(48, 18), 6)
        self.assertEqual(gcd(35, 12), 1)
        self.assertEqual(gcd(100, 25), 25)
        self.assertEqual(gcd(7, 13), 1)
        self.assertEqual(gcd(0, 5), 5)
        self.assertEqual(gcd(5, 0), 5)

    def test_extended_gcd_bezout_identity(self) -> None:
        """Verify Bezout's identity: a*x + b*y == gcd(a, b) for multiple pairs."""
        test_pairs = [
            (48, 18),
            (35, 12),
            (101, 103),
            (17, 3120),
            (123456, 7890),
            (240, 46),
        ]
        for a, b in test_pairs:
            with self.subTest(a=a, b=b):
                g, x, y = extended_gcd(a, b)
                self.assertEqual(a * x + b * y, g)
                self.assertEqual(g, gcd(a, b))

    def test_mod_inverse(self) -> None:
        """Test modular inverse where (a * inv) % m == 1."""
        # 3 * 4 = 12 = 1 mod 11
        self.assertEqual(mod_inverse(3, 11), 4)

        # 17 * 2753 = 46801 = 1 mod 3120
        inv17 = mod_inverse(17, 3120)
        self.assertEqual((17 * inv17) % 3120, 1)

        # Inverse mod prime
        p = 1000000007
        a = 65537
        inv_a = mod_inverse(a, p)
        self.assertEqual((a * inv_a) % p, 1)

    def test_mod_inverse_non_coprime_raises_error(self) -> None:
        """Verify ValueError is raised when gcd(a, m) != 1."""
        with self.assertRaises(ValueError):
            mod_inverse(6, 9)  # gcd(6, 9) = 3 != 1

        with self.assertRaises(ValueError):
            mod_inverse(14, 28)  # gcd(14, 28) = 14 != 1

        with self.assertRaises(ValueError):
            mod_inverse(5, -10)  # non-positive modulus

    def test_eea_precomputation_layer(self) -> None:
        """Test EEA experimental layer caching and reproducible authentication."""
        base_key = b"secret-test-key-32-bytes-long!!"
        layer = EEAPrecomputationLayer(base_key)

        multiplier = 65537
        inv, derived_key = layer.precompute_parameter(multiplier)
        self.assertEqual(len(derived_key), 32)

        # Second call should retrieve from cache
        inv2, derived_key2 = layer.precompute_parameter(multiplier)
        self.assertEqual(inv, inv2)
        self.assertEqual(derived_key, derived_key2)

        # Authenticate message
        msg = b"Firmware update payload"
        tag1 = layer.authenticate_with_eea(msg, multiplier)
        tag2 = layer.authenticate_with_eea(msg, multiplier)
        self.assertEqual(tag1, tag2)
        self.assertEqual(len(tag1), 32)


if __name__ == "__main__":
    unittest.main()
