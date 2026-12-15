"""Crypto package for EV Wallbox Security System."""

from .sha256_module import (
    sha256_bytes,
    sha256_hex,
    generate_secret_key,
    demonstrate_avalanche,
)
from .hmac_module import (
    normalize_key,
    standard_hmac,
    standard_hmac_bytes,
    educational_hmac,
    educational_hmac_bytes,
    verify_hmac,
    PrecomputedHMACSHA256,
)
from .eea_module import (
    gcd,
    extended_gcd,
    mod_inverse,
    EEAPrecomputationLayer,
)

__all__ = [
    "sha256_bytes",
    "sha256_hex",
    "generate_secret_key",
    "demonstrate_avalanche",
    "normalize_key",
    "standard_hmac",
    "standard_hmac_bytes",
    "educational_hmac",
    "educational_hmac_bytes",
    "verify_hmac",
    "PrecomputedHMACSHA256",
    "gcd",
    "extended_gcd",
    "mod_inverse",
    "EEAPrecomputationLayer",
]
