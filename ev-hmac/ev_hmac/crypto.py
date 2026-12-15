"""Cryptographic primitives used by the EV wallbox prototype."""

from __future__ import annotations

import hashlib
import hmac

SHA256_BLOCK_SIZE = hashlib.sha256().block_size


def normalize_hmac_key(key: bytes) -> bytes:
    """Normalize a key to SHA-256's 64-byte HMAC block size."""
    if len(key) > SHA256_BLOCK_SIZE:
        key = hashlib.sha256(key).digest()
    return key.ljust(SHA256_BLOCK_SIZE, b"\x00")


def _padded_key(key: bytes, pad_byte: int) -> bytes:
    normalized_key = normalize_hmac_key(key)
    return bytes(byte ^ pad_byte for byte in normalized_key)


def standard_hmac_sha256(key: bytes, message: bytes) -> bytes:
    """Calculate HMAC-SHA-256 with Python's standard library."""
    return hmac.new(key, message, hashlib.sha256).digest()


def educational_hmac_sha256(key: bytes, message: bytes) -> bytes:
    """Build HMAC explicitly; hashlib supplies SHA-256, not HMAC.

    HMAC(K, m) = H((K' XOR opad) || H((K' XOR ipad) || m)).
    Return the raw 32-byte tag; use .hex() only for display.
    """
    inner_pad = _padded_key(key, 0x36)
    outer_pad = _padded_key(key, 0x5C)
    inner_digest = hashlib.sha256(inner_pad + message).digest()
    return hashlib.sha256(outer_pad + inner_digest).digest()


class PrecomputedHMACSHA256:
    """Reuse fixed inner and outer hash states for one key."""

    def __init__(self, key: bytes) -> None:
        self._inner_state = hashlib.sha256(_padded_key(key, 0x36))
        self._outer_state = hashlib.sha256(_padded_key(key, 0x5C))

    def digest(self, message: bytes) -> bytes:
        """Calculate HMAC-SHA-256 for a message."""
        inner = self._inner_state.copy()
        inner.update(message)

        outer = self._outer_state.copy()
        outer.update(inner.digest())
        return outer.digest()


def extended_gcd(a: int, b: int) -> tuple[int, int, int]:
    """Return gcd(a, b), x, and y such that a*x + b*y == gcd(a, b)."""
    if b == 0:
        return a, 1, 0

    gcd_value, x1, y1 = extended_gcd(b, a % b)
    return gcd_value, y1, x1 - (a // b) * y1


def modular_inverse(value: int, modulus: int) -> int:
    """Return value's inverse modulo modulus, when it exists."""
    gcd_value, coefficient, _ = extended_gcd(value, modulus)
    if gcd_value != 1:
        raise ValueError("A modular inverse exists only when gcd(value, modulus) is 1")
    return coefficient % modulus
