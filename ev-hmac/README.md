# EV Wallbox OTA Firmware Security System

A modular security architecture for Over-the-Air (OTA) firmware authentication and integrity verification in Electric Vehicle (EV) charging stations using **HMAC-SHA-256**, an **Extended Euclidean Precomputation Layer**, anti-replay monotonic counters, an attack simulation engine, and an empirical benchmarking suite.

## Presentation and usage documentation

- [User Guide](./USER_GUIDE.md) - setup, dashboard walkthrough, demos, commands, and troubleshooting.
- [Project Presentation Notes](./PROJECT_PRESENTATION.md) - problem statement, architecture, cryptography, attacks, benchmarks, and caveats.

---

## Architecture Overview

```text
                    ┌──────────────────────────────┐
                    │      EV COMPANY SERVER       │
                    │                              │
                    │  firmware_v2.bin (Metadata)  │
                    └──────────────┬───────────────┘
                                   │
                                   │ Firmware + Monotonic Sequence
                                   ▼
                    ┌──────────────────────────────┐
                    │     HMAC-SHA-256 ENGINE      │
                    │                              │
                    │  Shared Secret Key (256-bit) │
                    │  Canonical Serialization     │
                    │  HMAC Generation             │
                    └──────────────┬───────────────┘
                                   │
                    ┌──────────────┴───────────────┐
                    │ (Optional Experimental)      │
                    │ EEA Precomputation Layer     │
                    └──────────────┬───────────────┘
                                   │
                             Firmware Package
                          (Metadata + Payload +
                            Sequence + HMAC)
                                   │
                                   ▼
              ┌────────────────────────────────────────┐
              │               EV WALLBOX               │
              │                                        │
              │  1. Check Device Addressing            │
              │  2. Verify Monotonic Sequence          │
              │  3. Recalculate Expected HMAC          │
              │  4. Constant-Time Verification         │
              │  5. Verify Payload SHA-256 Checksum    │
              │                                        │
              │       ┌─────────────────┴─────────────────┐
              │       ▼                                   ▼
              │   VALID (✓)                           INVALID (✗)
              │   - Approved                          - Reject
              │   - Install Firmware                  - Alert Admin
              │   - Increment Sequence                - Preserve State
              │   - Set Status: ONLINE                - Trigger Audit Log
              └────────────────────────────────────────┘
                                   ▲
                                   │ Intercept / Tamper / Replay
                                   │
                    ┌──────────────┴───────────────┐
                    │        ATTACK ENGINE         │
                    │                              │
                    │  - Firmware Tampering        │
                    │  - Replay Attack             │
                    │  - Forged / Wrong Key        │
                    │  - Wrong Device ID           │
                    └──────────────────────────────┘
```

---

## Project Structure

```text
EV-Wallbox-Security/
│
├── app.py                      # Unified Streamlit & Standalone Web/CLI Dashboard
├── requirements.txt            # Project dependencies
├── README.md                   # Comprehensive system documentation
├── PROJECT_REPORT.md           # Full engineering and security analysis report
│
├── crypto/                     # Core Cryptographic Primitives
│   ├── __init__.py
│   ├── sha256_module.py        # SHA-256 digest and key generation
│   ├── hmac_module.py          # Standard HMAC, RFC 2104 Educational HMAC, Precomputed
│   └── eea_module.py           # GCD, Extended GCD, Modular Inverse, EEA Layer
│
├── wallbox/                    # Wallbox Simulator & Protocol
│   ├── __init__.py
│   ├── firmware.py             # Firmware metadata & binary generation
│   ├── protocol.py             # EVCompanyServer, canonical serialization, OTA packets
│   └── charger.py              # EVWallbox state machine, verification pipeline
│
├── attacks/                    # Threat Modeling & Exploit Simulations
│   ├── __init__.py
│   ├── tampering.py            # Payload tampering with authentic MAC
│   ├── replay.py               # Replay of previously accepted sequence numbers
│   └── wrong_key.py            # Forged HMAC and device mismatch attacks
│
├── benchmarks/                 # Empirical Performance Benchmarks
│   ├── __init__.py
│   └── benchmark.py            # Methods, verification, payload scaling, fleet scaling
│
├── tests/                      # Automated Unit & Integration Tests
│   ├── __init__.py
│   ├── test_hmac.py            # RFC 4231 vectors and key-boundary tests
│   ├── test_eea.py             # Bezout identity, modular inverse, non-coprime error
│   └── test_attacks.py         # Full attack mitigation verification (all 5 attacks)
│
├── data/
│   └── firmware/               # Sample firmware binaries (v1.0, v2.0, v2.1_malicious)
│
└── screenshots/                # UI and terminal execution captures
```

---

## Implementation Areas and Individual Contribution

### Cryptography & HMAC
- **SHA-256:** Used for payload checksums and the HMAC-SHA-256 construction.
- **256-Bit Secret Key:** Cryptographically strong key generation using `secrets.token_bytes(32)`.
- **Educational HMAC Construction:** Explicit implementation of RFC 2104 / FIPS 198-1:
  $$\text{HMAC}(K, m) = H((K' \oplus opad) \parallel H((K' \oplus ipad) \parallel m))$$
  Includes key normalization ($> 64$ bytes hashed, $< 64$ bytes zero-padded) and XOR padding with $ipad = \text{0x36}$, $opad = \text{0x5C}$.
- **Verification:** Constant-time tag comparison via `hmac.compare_digest` to defend against timing attacks. Verified against official IETF RFC 4231 test vectors.

### Extended Euclidean Algorithm (EEA)
- **Euclidean Algorithm & Extended GCD:** Implemented in `crypto/eea_module.py`:
  $$a \cdot x + b \cdot y = \gcd(a, b)$$
- **Modular Multiplicative Inverse:** Calculates $a^{-1} \pmod m$ such that $(a \cdot x) \equiv 1 \pmod m$. Validates that a modular inverse exists if and only if $\gcd(a, m) = 1$.
- **Experimental Precomputation Layer:** Investigates an EEA-based key preprocessing and parameter derivation layer (`EEAPrecomputationLayer`).
- **Defensible Finding:** Confirms empirically that while EEA precomputes modular parameters, it does not accelerate SHA-256 block compression in software. This honest, empirical result provides strong scientific validity in project examinations.

### EV Wallbox Simulator
- **Firmware Metadata & Manifest:** Structured representation of firmware image version, release date, hash, target device, and maximum charging current (`16A`).
- **Company Server:** Manages registered devices, shared symmetric keys, and assigns strictly monotonic sequence numbers.
- **EV Wallbox Station:** Simulates wallbox controller hardware (`wallbox/charger.py`). Enforces strict verification:
  1. Checks target device ID matches local unit.
  2. Enforces monotonic sequence numbers ($S_{incoming} > S_{last}$).
  3. Recalculates expected HMAC-SHA-256.
  4. Cross-verifies payload SHA-256 against metadata manifest.
  5. State transition: atomic installation to `ONLINE` upon success; rejects and logs security alerts on mismatch.

### Attacker & Security Testing
- **Attack 1 (Firmware Tampering):** Modifies firmware payload (e.g., changes charging limit from `16A` to `64A`), keeping original HMAC. Wallbox detects checksum/MAC failure $\to$ `🚨 TAMPERING DETECTED`.
- **Attack 2 (Replay Attack):** Replays a previously valid packet (sequence $14$ or $15$). Wallbox detects $S \le S_{last}$ $\to$ `❌ REPLAY ATTACK DETECTED`.
- **Attack 3 (Wrong Key Attack):** Attacker signs update with an unauthorized key. Constant-time HMAC comparison fails $\to$ `❌ HMAC MISMATCH / FORGED KEY`.
- **Attack 4 (Wrong Device Attack):** Package targeted for `EV-WALLBOX-001` is delivered to `EV-WALLBOX-002`. Device addressing check rejects packet $\to$ `❌ DEVICE ID MISMATCH`.

### Performance Benchmarking
- **Generation Methods:** Compares Standard HMAC, Educational HMAC, Precomputed State HMAC, and EEA Layer across 1,000 iterations.
- **Generation vs. Verification:** Separately benchmarks tag generation time vs. constant-time verification time.
- **Payload Scaling:** Evaluates throughput across 1 KB, 10 KB, 100 KB, 1 MB, and 5 MB firmware images.
- **Fleet Scalability:** Measures server broadcast signing and fleet-wide verification across 10, 100, 500, and 1,000 wallbox units.

---

## Empirical Benchmark Results

Measured on Linux (x86_64, Python 3.14):

### 1. HMAC Methods Comparison (1,000 runs, 1 KB)
| Implementation | Latency (µs / op) | Notes |
|---|---|---|
| **Standard HMAC-SHA-256** | **6.24 µs** | Optimized native C implementation |
| **Educational HMAC (RFC 2104)** | **17.63 µs** | Pure Python bitwise padding & hashing |
| **Precomputed State HMAC** | **2.98 µs** | Reuses pre-hashed inner/outer key states |
| **EEA Precomputation Layer** | **6.61 µs** | Modular inverse parameter derivation |

### 2. Payload Size Scaling
| Firmware Size | Standard HMAC | Precomputed HMAC | EEA Experimental | Throughput |
|---|---|---|---|---|
| **1 KB** | 0.006 ms | 0.003 ms | 0.010 ms | ~170 MB/s |
| **10 KB** | 0.014 ms | 0.012 ms | 0.017 ms | ~683 MB/s |
| **100 KB** | 0.120 ms | 0.113 ms | 0.120 ms | ~814 MB/s |
| **1 MB** | 1.147 ms | 1.123 ms | 1.161 ms | ~872 MB/s |
| **5 MB** | 5.626 ms | 5.601 ms | 5.761 ms | ~889 MB/s |

### 3. Fleet Scalability (10 KB image per station)
| Fleet Size | Server Signing | Fleet Verification | Total Fleet Time | Verification Success |
|---|---|---|---|---|
| **10 units** | 2.00 ms | 2.61 ms | 4.61 ms | 100% OK |
| **100 units** | 18.61 ms | 20.10 ms | 38.71 ms | 100% OK |
| **500 units** | 92.52 ms | 108.79 ms | 201.31 ms | 100% OK |
| **1000 units** | 203.55 ms | 202.31 ms | 405.86 ms | 100% OK |

---

## How to Run

### 1. Run Automated Unit Tests (All 25 Tests)
```bash
python3 -m unittest discover -s tests -v
```
Or run individual test modules:
```bash
python3 tests/test_hmac.py
python3 tests/test_eea.py
python3 tests/test_attacks.py
```

### 2. Run Performance Benchmarks
```bash
python3 benchmarks/benchmark.py
```

### 3. Launch the Interactive Cyber-Security Dashboard

Run with zero dependencies (powered by Python's built-in HTTP server):
```bash
python3 app.py
```
Open **`http://localhost:8501/`** in your browser.

The UI features a clean top navigation bar with five straightforward tabs:
1. **⚡ Pipeline:** Interactive visual trace of the update flow (Server ➔ HMAC ➔ Transit ➔ Wallbox ➔ Verdict) with an authentic update control.
2. **🛡️ Station:** EV Wallbox hardware monitoring (Voltage, Temperature, Max Current, Installed Firmware, Sequence Number, Secret Key, and live audit terminal).
3. **🚨 Attacks:** Side-by-side threat simulation cards (Tampering, Replay, Forged Key, Wrong Device) showing why the wallbox blocks each attack.
4. **📊 Benchmarks:** Empirical charts for HMAC method latencies, throughput scaling (1 KB to 5 MB), and multi-device fleet verification.
5. **EEA evaluation:** The benchmark suite measures the Extended Euclidean Algorithm precomputation layer alongside standard and cached-state HMAC.

#### TypeScript Frontend Architecture & Enterprise Theme
The frontend is written in TypeScript and styled with an enterprise Cobalt & Slate design system (inspired by Linear / Stripe / Cloudflare):
- **TypeScript Source Code:** Located in [`frontend/src/`](./frontend/src/):
  - [`frontend/src/types.ts`](./frontend/src/types.ts): Strongly typed definitions for telemetry, packages, attack payloads, and benchmark results.
  - [`frontend/src/api.ts`](./frontend/src/api.ts): Asynchronous client methods for querying backend endpoints.
  - [`frontend/src/app.ts`](./frontend/src/app.ts): Object-oriented application controller managing themes, real-time polling, and interactive labs.
- **Production Asset Compilation:**
  ```bash
  bun build frontend/src/app.ts --outfile=web/js/app.js --target=browser
  ```
- **Dual-Mode Enterprise Theme:** Features 1-click toggle between Enterprise Dark Mode (Charcoal Obsidian `#090d16` with Cobalt `#3b82f6`) and Clean Enterprise Light Mode (Crisp White `#ffffff` with Zinc `#0f172a`), with zero external font or CDN dependencies.

---

## Security Verification Summary

| Threat / Test Case | Attack Vector | Security Mechanism | System Response |
|---|---|---|---|
| **Legitimate Update** | Authentic package with key & sequence | Valid HMAC & monotonic sequence | ✓ Approved & Installed |
| **Firmware Tampering** | Payload modified from 16A to 64A | Constant-time HMAC comparison | 🚨 Tampering Detected (Rejected) |
| **Replay Attack** | Resending previous sequence 14/15 | Monotonic sequence check ($S > S_{last}$) | ❌ Replay Detected (Rejected) |
| **Forged Key** | Package signed with attacker key | Pre-shared key mismatch in HMAC | ❌ HMAC Mismatch (Rejected) |
| **Mismatched Device** | Package routed to wrong charger | Hardware Device ID verification | ❌ Device Mismatch (Rejected) |
| **Timing Attack** | Side-channel comparison timing | `hmac.compare_digest` constant-time | ✓ Leak-Free Constant Time |
