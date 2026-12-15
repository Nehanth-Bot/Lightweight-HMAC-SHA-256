"""Extended Euclidean Algorithm (EEA) and Modular Inversion Module.

Extended Euclidean Algorithm and experimental optimization.
Investigates an Extended-Euclidean-based precomputation layer to evaluate
whether modular preprocessing reduces computational overhead in simulated
authentication workflows.
"""

from __future__ import annotations

import hashlib
from typing import Tuple


def gcd(a: int, b: int) -> int:
    """Calculate greatest common divisor of a and b using standard Euclidean algorithm."""
    a, b = abs(a), abs(b)
    while b:
        a, b = b, a % b
    return a


def extended_gcd(a: int, b: int) -> Tuple[int, int, int]:
    """Extended Euclidean Algorithm.
    
    Returns (gcd, x, y) such that:
        a * x + b * y = gcd(a, b) (Bezout's Identity)
    """
    if b == 0:
        return abs(a), (1 if a >= 0 else -1), 0

    gcd_val, x1, y1 = extended_gcd(b, a % b)
    x = y1
    y = x1 - (a // b) * y1
    return gcd_val, x, y


def mod_inverse(a: int, m: int) -> int:
    """Calculate modular inverse x such that (a * x) % m == 1.
    
    Raises ValueError if gcd(a, m) != 1 (modular inverse does not exist).
    """
    if m <= 0:
        raise ValueError(f"Modulus must be positive, got {m}")
    gcd_val, x, _ = extended_gcd(a, m)
    if gcd_val != 1:
        raise ValueError(f"Modular inverse does not exist: gcd({a}, {m}) = {gcd_val} != 1")
    return x % m


class EEAPrecomputationLayer:
    """Experimental authentication precomputation layer based on Extended Euclidean Algorithm.
    
    Concept:
        In some proposed cryptographic architectures, key schedules or session
        authenticator parameters are derived using modular transformations (e.g.,
        Diffie-Hellman exponent blinding, session nonce masking, or affine subkey
        derivations).
        
        This layer derives session-specific masked authentication parameters using
        modular inversion calculated via Extended Euclidean Algorithm:
            Derived Subkey = H(Key || (session_seed * inv_mod) mod Prime)
        and caches pre-computed session masks for accelerated authentication.
        
    Evaluation:
        As highlighted in project guidelines, we experimentally evaluate whether this
        layer reduces computational overhead or introduces extra arithmetic steps.
    """

    # 256-bit safe prime for modular preprocessing
    DEFAULT_PRIME: int = (
        0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEFFFFFC2F
    )

    def __init__(self, base_key: bytes, modulus: int = DEFAULT_PRIME) -> None:
        self.base_key = base_key
        self.modulus = modulus
        self._cache: dict[int, tuple[int, bytes]] = {}

    def precompute_parameter(self, multiplier: int) -> tuple[int, bytes]:
        """Precompute modular inverse and derive cached key parameter."""
        if multiplier in self._cache:
            return self._cache[multiplier]

        # Use EEA to compute modular inverse
        inv = mod_inverse(multiplier, self.modulus)

        # Derive experimental subkey using SHA-256 compression
        inv_bytes = inv.to_bytes(32, byteorder="big")
        derived_key = hashlib.sha256(self.base_key + inv_bytes).digest()

        self._cache[multiplier] = (inv, derived_key)
        return inv, derived_key

    def authenticate_with_eea(self, message: bytes, multiplier: int = 65537) -> bytes:
        """Authenticate message using the EEA-precomputed derived key schedule."""
        _, derived_key = self.precompute_parameter(multiplier)
        from .hmac_module import standard_hmac_bytes
        return standard_hmac_bytes(derived_key, message)
