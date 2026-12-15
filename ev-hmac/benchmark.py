"""Command-line benchmark for HMAC implementations and EEA."""

from __future__ import annotations

import secrets
import timeit

from ev_hmac.crypto import (
    PrecomputedHMACSHA256,
    modular_inverse,
    standard_hmac_sha256,
)


def benchmark() -> None:
    key = secrets.token_bytes(32)
    repetitions = 200

    print("size,standard_us,precomputed_us,eea_us")
    for size in (256, 1024, 4096, 16384):
        firmware = secrets.token_bytes(size)
        precomputed = PrecomputedHMACSHA256(key)

        timings = {
            "standard": timeit.timeit(
                lambda: standard_hmac_sha256(key, firmware),
                number=repetitions,
            ),
            "precomputed": timeit.timeit(
                lambda: precomputed.digest(firmware),
                number=repetitions,
            ),
            "eea": timeit.timeit(
                lambda: modular_inverse(17, 3120),
                number=repetitions,
            ),
        }

        values = [size]
        values.extend(timings[name] * 1_000_000 / repetitions for name in timings)
        print(",".join(f"{value:.3f}" for value in values))


if __name__ == "__main__":
    benchmark()
