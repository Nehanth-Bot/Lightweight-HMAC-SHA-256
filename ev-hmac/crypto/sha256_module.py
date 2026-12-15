"""SHA-256 hashing and avalanche effect demonstration for EV Wallbox Security.

Cryptography and HMAC support.
"""

from __future__ import annotations

import hashlib
import secrets


def sha256_bytes(data: bytes) -> bytes:
    """Calculate the 32-byte raw SHA-256 digest of data."""
    return hashlib.sha256(data).digest()


def sha256_hex(data: bytes) -> str:
    """Calculate the 64-character hexadecimal SHA-256 digest of data."""
    return hashlib.sha256(data).hexdigest()


def generate_secret_key(num_bytes: int = 32) -> bytes:
    """Generate a cryptographically secure random key (default: 256 bits)."""
    return secrets.token_bytes(num_bytes)


def count_differing_bits(digest1: bytes, digest2: bytes) -> int:
    """Count bitwise differences (Hamming distance) between two equal-length digests."""
    if len(digest1) != len(digest2):
        raise ValueError("Digests must have identical lengths to compare bits")
    return sum(bin(b1 ^ b2).count("1") for b1, b2 in zip(digest1, digest2))


def demonstrate_avalanche(
    message1: bytes = b"Firmware Version 2.0",
    message2: bytes = b"Firmware Version 2.1",
) -> dict:
    """Demonstrate the SHA-256 avalanche effect between two messages.
    
    A single-character or single-bit change in input causes approximately 50%
    of the 256 output bits to flip pseudorandomly.
    """
    digest1 = sha256_bytes(message1)
    digest2 = sha256_bytes(message2)
    flipped_bits = count_differing_bits(digest1, digest2)
    total_bits = len(digest1) * 8
    ratio = (flipped_bits / total_bits) * 100.0

    return {
        "message1": message1.decode("utf-8", errors="replace"),
        "message2": message2.decode("utf-8", errors="replace"),
        "digest1_hex": digest1.hex(),
        "digest2_hex": digest2.hex(),
        "differing_bits": flipped_bits,
        "total_bits": total_bits,
        "percentage_flipped": round(ratio, 2),
    }
