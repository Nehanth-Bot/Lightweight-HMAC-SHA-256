# Individual Project Report — Part 2: Extended Euclidean Algorithm and Mathematical Analysis

**Course:** CSET357  
**Group:** G07  
**Student Name:** Nehanth Karnati  
**Enrollment ID:** `S24CSEU2541`  
**Faculty Guide:** Dr. Sachin Choudhary, Bennett University, Greater Noida, India  
**Project Title:** Lightweight HMAC-SHA-256 via Extended Euclidean Reductions for EV Wallboxes  

---

## 1. Assigned Part & Abstract

This report documents **Part 2 (Extended Euclidean Algorithm and Mathematical Analysis)** of Group G07's EV Wallbox OTA Security System. My work implements Euclidean GCD, iterative Extended GCD with step-by-step tracing, modular inverse calculation, Bézout identity verification, and a scientifically honest experimental evaluation of the project proposal's EEA-based precomputation hypothesis.

---

## 2. Technical Objectives

1. Implement `gcd(a, b)` using Euclidean division.
2. Implement iterative `extended_gcd(a, b)` returning `(g, x, y)` satisfying $a x + b y = g$ without recursion-depth risks on 256-bit operands.
3. Implement `extended_gcd_steps(a, b)` to power the interactive step table in the Streamlit EEA Lab.
4. Implement `mod_inverse(a, m)` with strict validation (`m > 1` and $\gcd(a, m) = 1$) and `verify_bezout_identity()`.
5. Investigate EEA modular-inverse precomputation in an isolated experimental module (`crypto/optimization.py`) without altering standardized HMAC-SHA-256.

---

## 3. Files & Functions Implemented

| File | Function / Class | Purpose |
| :--- | :--- | :--- |
| `crypto/eea_module.py` | `gcd(a, b)` | Computes $\gcd(|a|, |b|)$ via iterative modulo reduction. |
| `crypto/eea_module.py` | `extended_gcd(a, b)` | Iterative EEA returning `(g, x, y)` for Bézout's identity. |
| `crypto/eea_module.py` | `extended_gcd_steps(a, b)` | Records quotient, remainder, and `(x, y)` per step for UI display. |
| `crypto/eea_module.py` | `mod_inverse(a, m)` | Computes $a^{-1} \bmod m$ or raises `ValueError` when non-coprime. |
| `crypto/eea_module.py` | `verify_bezout_identity(a, b, g, x, y)` | Verifies $a x + b y = g = \gcd(a, b)$. |
| `crypto/optimization.py` | `EEAPrecomputationExperiment` | Isolated experimental layer computing `derived_key = SHA-256(base_key || inv_bytes)`. |
| `crypto/optimization.py` | `perform_precomputation(...)` | Standalone EEA inversion + derived key generation with timing. |
| `crypto/optimization.py` | `benchmark_precomputation(...)` | Compares Standard HMAC vs EEA Cold vs EEA Cached with `time.perf_counter()`. |
| `tests/test_eea.py` | `pytest` unit test suite | Tests GCD, Bézout identities, 256-bit primes, non-coprime errors, and benchmarks. |

---

## 4. Mathematical & Security Analysis

### 4.1 Why EEA Does Not Accelerate SHA-256 or HMAC
Standardized SHA-256 (FIPS 180-4) is an ARX-style Merkle–Damgård compression function built from 32-bit bitwise operations (`AND`, `XOR`, `NOT`, `ROTR`, `SHR`) and additions modulo $2^{32}$. Standardized HMAC (RFC 2104) applies bitwise XOR against fixed 64-byte `ipad` (`0x36`) and `opad` (`0x5C`) constants. Neither primitive operates over $\mathbb{Z}_m^*$ modular multiplicative inverses.

### 4.2 Honest Experimental Integration Boundary
Rather than fabricating an invalid algebraic rewrite of SHA-256, `crypto/optimization.py` isolates EEA precomputation to an experimental session-key masking step:
1. Compute $r^{-1} \bmod P$ using `mod_inverse(multiplier, DEFAULT_PRIME_256)` (`secp256k1` 256-bit prime).
2. Derive an experimental session key `K_exp = SHA-256(base_key || r^-1)`.
3. Measure:
   - **Cold EEA**: recomputing EEA + key derivation + HMAC on every message.
   - **Cached EEA**: precomputing `K_exp` once and caching it for repeated HMAC calls.
   - **Baseline**: standard `hmac.new(base_key, msg, sha256)`.

Empirical runs demonstrate that cold EEA adds measurable modular-inversion overhead, while cached EEA merely converges back to standard HMAC performance.

---

## 5. Integration & Testing Summary

- Integrated into Page 4 (**EEA Mathematics Lab**) and Page 6 (**Performance Analysis**) of `app.py`.
- Verified across small integers, negative inputs, zero edge cases, non-coprime error handling, and 256-bit prime moduli in `tests/test_eea.py`.
- *[Observed `pytest` and benchmark values recorded in `TESTING_REPORT.md` and `PROJECT_REPORT.md`.]*

---

## 6. Conclusion & Viva Takeaways

Part 2 delivers mathematically exact EEA tooling while upholding scientific integrity: it demonstrates why EEA cannot optimize SHA-256 internals and quantifies the real overhead of modular precomputation empirically.
