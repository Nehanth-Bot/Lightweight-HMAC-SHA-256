"""HMAC-SHA-256 implementation and verification for EV Wallbox Security.

Cryptography and HMAC support.
Implements RFC 2104 / FIPS 198-1 HMAC construction:
HMAC(K, m) = H((K' XOR opad) || H((K' XOR ipad) || m))
"""

from __future__ import annotations

import hashlib
import hmac

SHA256_BLOCK_SIZE = 64  # 512 bits / 8 bytes
SHA256_OUTPUT_SIZE = 32  # 256 bits / 8 bytes
IPAD_BYTE = 0x36
OPAD_BYTE = 0x5C


def normalize_key(key: bytes, block_size: int = SHA256_BLOCK_SIZE) -> bytes:
    """Normalize HMAC key to exactly block_size (64 bytes for SHA-256).
    
    If key > block_size: key = H(key) (32 bytes for SHA-256)
    If key < block_size: zero-pad on the right to block_size.
    """
    if len(key) > block_size:
        key = hashlib.sha256(key).digest()
    return key.ljust(block_size, b"\x00")


def _xor_pad(normalized_key: bytes, pad_byte: int) -> bytes:
    """XOR each byte of normalized key with the given pad byte."""
    return bytes(b ^ pad_byte for b in normalized_key)


def standard_hmac_bytes(key: bytes, message: bytes) -> bytes:
    """Calculate HMAC-SHA-256 using Python's standard library hmac module."""
    return hmac.new(key, message, hashlib.sha256).digest()


def standard_hmac(key: bytes, message: bytes) -> str:
    """Calculate HMAC-SHA-256 returning a 64-character lowercase hex string."""
    return hmac.new(key, message, hashlib.sha256).hexdigest()


def educational_hmac_bytes(key: bytes, message: bytes) -> bytes:
    """Educational HMAC construction implementing RFC 2104 from scratch.
    
    Formula:
        HMAC(K, m) = H((K' XOR opad) || H((K' XOR ipad) || m))
    
    Uses hashlib for SHA-256 compression, but performs all HMAC key normalization,
    inner padding (0x36), and outer padding (0x5C) explicitly.
    """
    norm_key = normalize_key(key, SHA256_BLOCK_SIZE)
    inner_pad = _xor_pad(norm_key, IPAD_BYTE)
    outer_pad = _xor_pad(norm_key, OPAD_BYTE)

    # Inner hash: H((K' XOR ipad) || message)
    inner_digest = hashlib.sha256(inner_pad + message).digest()

    # Outer hash: H((K' XOR opad) || inner_digest)
    outer_digest = hashlib.sha256(outer_pad + inner_digest).digest()
    return outer_digest


def educational_hmac(key: bytes, message: bytes) -> str:
    """Return educational HMAC-SHA-256 as a hex string."""
    return educational_hmac_bytes(key, message).hex()


def verify_hmac(
    key: bytes,
    message: bytes,
    mac_to_verify: str | bytes,
    use_educational: bool = False,
) -> bool:
    """Verify HMAC tag using constant-time comparison (hmac.compare_digest).
    
    Guards against timing attacks by ensuring comparison takes time
    independent of where matching characters differ.
    """
    if isinstance(mac_to_verify, str):
        calc_mac = (
            educational_hmac(key, message)
            if use_educational
            else standard_hmac(key, message)
        )
        return hmac.compare_digest(calc_mac.lower(), mac_to_verify.lower())
    else:
        calc_mac_bytes = (
            educational_hmac_bytes(key, message)
            if use_educational
            else standard_hmac_bytes(key, message)
        )
        return hmac.compare_digest(calc_mac_bytes, mac_to_verify)


class PrecomputedHMACSHA256:
    """Optimized HMAC precomputation layer reusing inner and outer hash states.
    
    Since (K' XOR ipad) and (K' XOR opad) are fixed for a given secret key,
    their initial SHA-256 states can be precomputed once. For every message,
    we clone the precomputed states rather than rehashing the 64-byte key pads.
    """

    def __init__(self, key: bytes) -> None:
        norm_key = normalize_key(key, SHA256_BLOCK_SIZE)
        inner_pad = _xor_pad(norm_key, IPAD_BYTE)
        outer_pad = _xor_pad(norm_key, OPAD_BYTE)

        self._inner_state = hashlib.sha256(inner_pad)
        self._outer_state = hashlib.sha256(outer_pad)

    def digest(self, message: bytes) -> bytes:
        """Calculate HMAC-SHA-256 for message reusing precomputed key states."""
        inner = self._inner_state.copy()
        inner.update(message)

        outer = self._outer_state.copy()
        outer.update(inner.digest())
        return outer.digest()

    def hexdigest(self, message: bytes) -> str:
        """Calculate HMAC-SHA-256 returning hex string."""
        return self.digest(message).hex()
