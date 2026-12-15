"""Performance Benchmarking Module for EV Wallbox Security.

Performance testing.
Conducts empirical timing benchmarks to compare:
1. Standard HMAC vs Educational HMAC vs Precomputed State vs EEA-based experimental layer
2. HMAC Generation time vs Verification time
3. Performance scaling across firmware image sizes (1 KB to 5 MB)
4. Multi-device fleet authentication scalability (10 to 1000 wallboxes)

All metrics are measured empirically using time.perf_counter().
"""

from __future__ import annotations

import os
import secrets
import sys
import time
from typing import Any

# Ensure project root is in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from crypto.hmac_module import (
    PrecomputedHMACSHA256,
    educational_hmac_bytes,
    standard_hmac_bytes,
    verify_hmac,
)
from crypto.eea_module import EEAPrecomputationLayer, mod_inverse


def benchmark_generation_methods(
    iterations: int = 1000,
    payload_size: int = 1024,
) -> dict[str, Any]:
    """Test 1: Compare HMAC generation times across implementations."""
    key = secrets.token_bytes(32)
    message = secrets.token_bytes(payload_size)
    precomputed = PrecomputedHMACSHA256(key)
    eea_layer = EEAPrecomputationLayer(key)

    # 1. Standard HMAC-SHA-256 (hashlib/hmac C-accelerated)
    t0 = time.perf_counter()
    for _ in range(iterations):
        standard_hmac_bytes(key, message)
    t_standard = time.perf_counter() - t0

    # 2. Educational HMAC-SHA-256 (pure Python key normalization + XOR padding)
    t0 = time.perf_counter()
    for _ in range(iterations):
        educational_hmac_bytes(key, message)
    t_educational = time.perf_counter() - t0

    # 3. Precomputed State HMAC (cached inner/outer SHA-256 states)
    t0 = time.perf_counter()
    for _ in range(iterations):
        precomputed.digest(message)
    t_precomputed = time.perf_counter() - t0

    # 4. Experimental EEA Precomputation Layer
    # Includes EEA modular inversion + key masking + HMAC calculation
    t0 = time.perf_counter()
    for i in range(iterations):
        eea_layer.authenticate_with_eea(message, multiplier=65537)
    t_eea = time.perf_counter() - t0

    return {
        "iterations": iterations,
        "payload_size_bytes": payload_size,
        "standard_total_s": t_standard,
        "standard_us_per_op": (t_standard / iterations) * 1_000_000,
        "educational_total_s": t_educational,
        "educational_us_per_op": (t_educational / iterations) * 1_000_000,
        "precomputed_total_s": t_precomputed,
        "precomputed_us_per_op": (t_precomputed / iterations) * 1_000_000,
        "eea_total_s": t_eea,
        "eea_us_per_op": (t_eea / iterations) * 1_000_000,
    }


def benchmark_generation_vs_verification(
    iterations: int = 1000,
    payload_size: int = 1024,
) -> dict[str, Any]:
    """Test 2: Measure HMAC Generation vs Verification separately."""
    key = secrets.token_bytes(32)
    message = secrets.token_bytes(payload_size)
    tag = standard_hmac_bytes(key, message)

    # Measure Generation Time
    t0 = time.perf_counter()
    for _ in range(iterations):
        standard_hmac_bytes(key, message)
    gen_time = time.perf_counter() - t0

    # Measure Verification Time (recalculates tag + constant-time comparison)
    t0 = time.perf_counter()
    for _ in range(iterations):
        verify_hmac(key, message, tag)
    ver_time = time.perf_counter() - t0

    return {
        "iterations": iterations,
        "payload_size_bytes": payload_size,
        "generation_total_s": gen_time,
        "generation_us_per_op": (gen_time / iterations) * 1_000_000,
        "verification_total_s": ver_time,
        "verification_us_per_op": (ver_time / iterations) * 1_000_000,
    }


def benchmark_payload_sizes(
    sizes: tuple[int, ...] = (1024, 10240, 102400, 1048576, 5242880),
    repetitions: int = 10,
) -> list[dict[str, Any]]:
    """Test 3: Benchmark throughput across firmware image sizes (1 KB to 5 MB)."""
    key = secrets.token_bytes(32)
    results = []

    for size in sizes:
        # Generate representative firmware binary buffer
        data = secrets.token_bytes(size)
        precomputed = PrecomputedHMACSHA256(key)
        eea_layer = EEAPrecomputationLayer(key)

        # Standard
        t0 = time.perf_counter()
        for _ in range(repetitions):
            standard_hmac_bytes(key, data)
        std_time = (time.perf_counter() - t0) / repetitions

        # Precomputed
        t0 = time.perf_counter()
        for _ in range(repetitions):
            precomputed.digest(data)
        pre_time = (time.perf_counter() - t0) / repetitions

        # EEA Experimental
        t0 = time.perf_counter()
        for _ in range(repetitions):
            eea_layer.authenticate_with_eea(data, multiplier=65537)
        eea_time = (time.perf_counter() - t0) / repetitions

        size_label = (
            f"{size // 1024} KB" if size < 1048576 else f"{size // 1048576} MB"
        )
        results.append({
            "size_bytes": size,
            "size_label": size_label,
            "standard_ms": std_time * 1000.0,
            "precomputed_ms": pre_time * 1000.0,
            "eea_experimental_ms": eea_time * 1000.0,
            "throughput_standard_mb_s": (size / (1024 * 1024)) / (std_time if std_time > 0 else 1e-9),
        })

    return results


def benchmark_multi_device_scaling(
    device_counts: tuple[int, ...] = (10, 100, 500, 1000),
    payload_size: int = 10240,  # 10 KB firmware metadata + manifest
) -> list[dict[str, Any]]:
    """Test 4: Simulate fleet update broadcast and verification for multiple wallboxes."""
    from wallbox.protocol import EVCompanyServer
    from wallbox.charger import EVWallbox

    firmware_payload = secrets.token_bytes(payload_size)
    scaling_results = []

    for count in device_counts:
        server = EVCompanyServer()
        wallboxes: list[EVWallbox] = []

        # Setup devices with unique pre-shared keys
        for i in range(count):
            dev_id = f"EV-WALLBOX-{i:04d}"
            key = secrets.token_bytes(32)
            server.register_device(dev_id, key, initial_sequence=10)
            wallboxes.append(EVWallbox(device_id=dev_id, secret_key=key, initial_sequence=10))

        # Measure server signing time for entire fleet
        t0 = time.perf_counter()
        packages = []
        for wb in wallboxes:
            pkg = server.create_update(
                device_id=wb.device_id,
                version="2.0.0",
                payload_bytes=firmware_payload,
            )
            packages.append(pkg)
        server_sign_time = time.perf_counter() - t0

        # Measure wallbox verification time for entire fleet
        t0 = time.perf_counter()
        verified_count = 0
        for wb, pkg in zip(wallboxes, packages):
            res = wb.receive_update(pkg)
            if res["success"]:
                verified_count += 1
        wallbox_verify_time = time.perf_counter() - t0

        scaling_results.append({
            "device_count": count,
            "server_signing_total_ms": server_sign_time * 1000.0,
            "server_us_per_device": (server_sign_time / count) * 1_000_000,
            "wallbox_verify_total_ms": wallbox_verify_time * 1000.0,
            "wallbox_us_per_device": (wallbox_verify_time / count) * 1_000_000,
            "total_fleet_time_ms": (server_sign_time + wallbox_verify_time) * 1000.0,
            "success_rate_percent": (verified_count / count) * 100.0,
        })

    return scaling_results


def run_all_benchmarks() -> dict[str, Any]:
    """Run the entire benchmark suite and display formatted results."""
    print("=" * 70)
    print("        EV WALLBOX SECURITY SYSTEM - PERFORMANCE BENCHMARK SUITE")
    print("=" * 70)

    print("\n[TEST 1] Comparing HMAC Generation Methods (1,000 iterations, 1 KB payload)...")
    res1 = benchmark_generation_methods(iterations=1000, payload_size=1024)
    print(f"  - Standard HMAC-SHA-256   : {res1['standard_us_per_op']:>8.2f} µs / op")
    print(f"  - Educational HMAC-SHA-256: {res1['educational_us_per_op']:>8.2f} µs / op")
    print(f"  - Precomputed HMAC States : {res1['precomputed_us_per_op']:>8.2f} µs / op")
    print(f"  - EEA Precomputation Layer: {res1['eea_us_per_op']:>8.2f} µs / op")

    print("\n[TEST 2] HMAC Generation vs Verification (1,000 iterations, 1 KB payload)...")
    res2 = benchmark_generation_vs_verification(iterations=1000, payload_size=1024)
    print(f"  - Generation Time         : {res2['generation_us_per_op']:>8.2f} µs / op")
    print(f"  - Verification Time       : {res2['verification_us_per_op']:>8.2f} µs / op")

    print("\n[TEST 3] Firmware Payload Size Scaling:")
    print(f"  {'Size':<10} | {'Standard HMAC':<15} | {'Precomputed':<15} | {'EEA Experimental':<18} | {'Throughput':<12}")
    print("  " + "-" * 75)
    res3 = benchmark_payload_sizes()
    for row in res3:
        print(
            f"  {row['size_label']:<10} | "
            f"{row['standard_ms']:>10.3f} ms   | "
            f"{row['precomputed_ms']:>10.3f} ms   | "
            f"{row['eea_experimental_ms']:>13.3f} ms   | "
            f"{row['throughput_standard_mb_s']:>7.2f} MB/s"
        )

    print("\n[TEST 4] Multi-Device Fleet Scaling (10 KB firmware package per unit):")
    print(f"  {'Fleet Size':<12} | {'Server Sign':<14} | {'Fleet Verify':<14} | {'Total Time':<14} | {'Status':<10}")
    print("  " + "-" * 75)
    res4 = benchmark_multi_device_scaling()
    for row in res4:
        print(
            f"  {row['device_count']:<12} | "
            f"{row['server_signing_total_ms']:>10.2f} ms   | "
            f"{row['wallbox_verify_total_ms']:>10.2f} ms   | "
            f"{row['total_fleet_time_ms']:>10.2f} ms   | "
            f"{row['success_rate_percent']:>5.0f}% OK"
        )

    print("\n" + "=" * 70)
    print("ANALYSIS SUMMARY:")
    print("  1. Standard HMAC leverages optimized native hashlib C extensions.")
    print("  2. Educational HMAC matches cryptographic correctness bit-for-bit.")
    print("  3. EEA precomputation provides modular parameter derivation but adds")
    print("     algebraic computation steps. In software simulation, it does not")
    print("     substitute SHA-256 block compression speed.")
    print("=" * 70)

    return {
        "test1_methods": res1,
        "test2_gen_vs_ver": res2,
        "test3_payload_sizes": res3,
        "test4_fleet_scaling": res4,
    }


if __name__ == "__main__":
    run_all_benchmarks()
