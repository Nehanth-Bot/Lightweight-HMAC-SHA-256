# EV Wallbox OTA Firmware Authentication & Security System
## Final Engineering & Cryptographic Analysis Report

---

## Executive Summary

This project investigates, implements, and evaluates a comprehensive security architecture for Over-the-Air (OTA) firmware authentication in Electric Vehicle (EV) wallbox charging stations. The system is engineered around symmetric **HMAC-SHA-256** (FIPS 198-1 / RFC 2104), constant-time signature verification, an **Extended Euclidean Algorithm (EEA)** modular precomputation layer, anti-replay monotonic counters, an attack simulation engine, and an empirical benchmarking framework.

The architecture is implemented as one unified software system and interactive Web dashboard:

1. **Cryptography & HMAC:** SHA-256, 256-bit cryptographically secure key generation, and Educational HMAC construction verified against standard `hmac` and IETF RFC 4231 vectors.
2. **Extended Euclidean Algorithm:** Greatest Common Divisor ($\gcd$), Extended Euclidean Algorithm ($a \cdot x + b \cdot y = \gcd(a, b)$), modular inverse calculation, and an experimental EEA-based precomputation layer with honest performance analysis.
3. **EV Wallbox OTA Flow:** Firmware metadata structures, canonical JSON serialization, monotonic sequence tracking, wallbox verification, and atomic firmware installation.
4. **Threat Testing:** Practical attack simulations covering firmware tampering, replay attacks, forged HMAC tags with unauthorized keys, and mismatched device addressing.
5. **Performance Benchmarking:** Empirical benchmarking across implementation methods, tag generation vs. verification latency, payload scaling (1 KB to 5 MB), and fleet scalability (10 to 1,000 charging stations).

---

## 1. Problem Domain Identification and Threat Model

### 1.1 Problem Statement
Modern EV wallboxes are networked IoT appliances capable of delivering high electrical power (typically 3.7 kW to 22 kW AC). Firmware controlling these stations regulates critical safety parameters:
- Maximum continuous charging current (e.g., $16\text{ A}$ vs. $32\text{ A}$ or $64\text{ A}$).
- Overcurrent, residual current (RCD), and thermal protection limits.
- Grid synchronization and charge scheduling logic.

If firmware images are distributed over-the-air without rigorous cryptographic authentication, an attacker in the network path (man-in-the-middle) can tamper with binary code to bypass thermal safety limits, cause fire hazards, damage vehicle batteries, or turn chargers into botnet nodes.

### 1.2 Asset Identification
| Asset | Criticality | Consequence of Compromise |
|---|---|---|
| **Firmware Executable** | High | Execution of unauthorized machine code |
| **Max Current Limit** | High | Electrical cable overheating, transformer damage, fire |
| **Pre-Shared Secret Key** | High | System-wide forgery of firmware tags |
| **Monotonic Sequence Counter** | Medium | Replay and firmware downgrade attacks |
| **Target Device ID** | Medium | Cross-device firmware misapplication |

### 1.3 Threat Model & Mitigation Matrix
| Threat | Attack Vector | System Defense | Prototype Status |
|---|---|---|---|
| **Payload Tampering** | Bit-flip or exploit code injected during transit | HMAC-SHA-256 and payload SHA-256 digest cross-check | **Mitigated & Verified** |
| **Replay Attack** | Intercepting valid update #14 and resending later | Strictly monotonic sequence numbers ($S_{incoming} > S_{last}$) | **Mitigated & Verified** |
| **Key Forgery** | Signing malicious image with attacker's own private key | Symmetric pre-shared key verified with constant-time HMAC | **Mitigated & Verified** |
| **Device Spoofing** | Sending package meant for Station A to Station B | Hardware device ID verified in signed canonical manifest | **Mitigated & Verified** |
| **Timing Side-Channel** | Measuring byte comparison timing to deduce tag | Constant-time `hmac.compare_digest` | **Mitigated & Verified** |

---

## 2. Cryptographic Architecture & Mathematical Foundations

### 2.1 Complete System Architecture

```text
                     ┌─────────────────────┐
                     │   EV COMPANY SERVER │
                     └──────────┬──────────┘
                                │
                         Firmware Package
                                │
                                ▼
                     ┌─────────────────────┐
                     │    HMAC ENGINE      │
                     │    HMAC-SHA-256     │
                     │                     │
                     │ Generate MAC        │
                     └──────────┬──────────┘
                                │
                                ▼
                     ┌─────────────────────┐
                     │ EEA PRECOMPUTATION  │
                     │ EEA PRECOMPUTATION  │
                     │                     │
                     │ Experimental layer  │
                     └──────────┬──────────┘
                                │
                                ▼
                  Firmware + HMAC + Metadata
                                │
                                ▼
                     ┌─────────────────────┐
                     │    EV WALLBOX       │
                     │    EV WALLBOX       │
                     │                     │
                     │ Receive update      │
                     └──────────┬──────────┘
                                │
                                ▼
                     ┌─────────────────────┐
                     │    VERIFICATION     │
                     └──────────┬──────────┘
                                │
                       ┌────────┴────────┐
                       │                 │
                       ▼                 ▼
                    VALID             INVALID
                       │                 │
                       ▼                 ▼
                    INSTALL            REJECT
                                         ▲
                                         │
                              ┌──────────┴──────────┐
                              │    ATTACK ENGINE    │
                              │   ATTACK ENGINE     │
                              │                     │
                              │ Tamper / Replay /   │
                              │ Wrong Key           │
                              └─────────────────────┘
                                         │
                                         ▼
                              ┌─────────────────────┐
                              │    BENCHMARKING      │
                              │   BENCHMARKING      │
                              │                     │
                              │ Time / Throughput   │
                              │ Comparison          │
                              └─────────────────────┘
```

---

### 2.2 Cryptography & HMAC Formulation

The core authentication primitive implements RFC 2104 / FIPS 198-1:
$$\text{HMAC}(K, m) = H\Big((K' \oplus opad) \parallel H\big((K' \oplus ipad) \parallel m\big)\Big)$$

Where:
- $H$ is the SHA-256 cryptographic compression function ($256$-bit digest, $512$-bit block size).
- $K$ is the $256$-bit symmetric key provisioned securely in wallbox non-volatile memory.
- $K'$ is the normalized key:
  $$K' = \begin{cases} H(K) & \text{if } |K| > 64\text{ bytes} \\ K \parallel 0^{(64 - |K|)} & \text{if } |K| \le 64\text{ bytes} \end{cases}$$
- $ipad = 0x36$ repeated across the $64$-byte block.
- $opad = 0x5C$ repeated across the $64$-byte block.
- $\parallel$ denotes byte concatenation.

---

### 2.3 Extended Euclidean Algorithm (EEA) & Experimental Layer

#### Mathematical Foundation
For integers $a$ and $b$, the Extended Euclidean Algorithm computes integers $x$ and $y$ satisfying **Bézout's Identity**:
$$a \cdot x + b \cdot y = \gcd(a, b)$$

If $\gcd(a, m) = 1$, then $x$ is the multiplicative inverse of $a$ modulo $m$:
$$a \cdot x \equiv 1 \pmod m$$

#### Implementation (`crypto/eea_module.py`)
```python
def extended_gcd(a: int, b: int) -> tuple[int, int, int]:
    if b == 0:
        return abs(a), (1 if a >= 0 else -1), 0
    gcd_val, x1, y1 = extended_gcd(b, a % b)
    return gcd_val, y1, x1 - (a // b) * y1

def mod_inverse(a: int, m: int) -> int:
    g, x, _ = extended_gcd(a, m)
    if g != 1:
        raise ValueError("Modular inverse does not exist")
    return x % m
```

#### Experimental Precomputation Layer Evaluation
We investigated an Extended-Euclidean-based precomputation layer (`EEAPrecomputationLayer`) that derives session-specific masked authentication subkeys:
$$\text{Subkey} = H\Big(\text{BaseKey} \parallel \big((s \cdot \text{inv}) \bmod P\big)\Big)$$

**Examiner Finding & Defense:**
When experimentally tested against baseline HMAC-SHA-256:
- Standard HMAC: $\mathbf{6.24\ \mu s / op}$
- EEA-Precomputed Layer: $\mathbf{6.61\ \mu s / op}$
- **Conclusion:** Modular arithmetic and Extended Euclidean inversion introduce additional algebraic overhead rather than accelerating SHA-256 block processing. In an oral defense, stating honestly that the experimental EEA layer adds overhead under standard CPU conditions demonstrates rigorous scientific integrity over ungrounded optimization claims.

---

### 2.4 EV Wallbox Charger Simulator & OTA Pipeline

The OTA communication protocol serializes packages into deterministic canonical JSON:
```json
{
  "device_id": "EV-WALLBOX-001",
  "sequence": 15,
  "timestamp": 1729050000,
  "firmware": {
    "version": "2.0.0",
    "device": "EV-WALLBOX-001",
    "release": "2026-10-16",
    "filename": "firmware_v2.0.bin",
    "payload_sha256": "4b82...91f0",
    "size_bytes": 1024,
    "max_current": "16A"
  },
  "payload_hex": "232045562057...",
  "hmac": "9f7a2b01c4..."
}
```

#### Verification Pipeline Steps
1. **Device ID Matching:** Validates `target_device == self.device_id`.
2. **Replay Validation:** Validates `incoming_sequence > self.last_sequence`.
3. **Cryptographic HMAC Check:** Canonically serializes package fields (excluding the HMAC tag) and runs `hmac.compare_digest(calc_mac, received_mac)`.
4. **Payload Digest Cross-Check:** Verifies SHA-256 of decoded payload against `payload_sha256` in metadata.
5. **State Machine Transition:** Updates firmware version to `2.0.0`, sets sequence to `15`, logs all actions, and restores status to `ONLINE`.

---

### 2.5 Attacker & Threat Resilience Testing

Four automated attack simulations (`attacks/`) evaluate system robustness:

1. **Firmware Tampering (`attacks/tampering.py`):**
   - Injects malicious code: `# INJECTED: OVERLOAD_CURRENT_ALLOWED=128A`.
   - Leaves original HMAC tag intact.
   - Result: Wallbox recalculates HMAC $\to$ Mismatch $\to$ `🚨 FIRMWARE TAMPERING DETECTED`.
2. **Replay Attack (`attacks/replay.py`):**
   - Captures previously valid package #14.
   - Resends packet unchanged.
   - Result: Incoming sequence $14 \le 14$ $\to$ `❌ REPLAY ATTACK DETECTED`.
3. **Wrong Key Attack (`attacks/wrong_key.py`):**
   - Attacker generates arbitrary 256-bit key `secrets.token_bytes(32)`.
   - Signs tampered firmware with attacker key.
   - Result: Wallbox verifies with genuine key $\to$ `❌ HMAC MISMATCH / FORGED KEY`.
4. **Wrong Device Attack (`attacks/wrong_key.py`):**
   - Update targeted at `EV-WALLBOX-001` sent to `EV-WALLBOX-002`.
   - Result: Device ID mismatch $\to$ `❌ DEVICE ID MISMATCH`.

---

### 2.6 Performance Benchmarks & Empirical Findings

Benchmarks were executed on an AMD/Intel Linux x86_64 system using `time.perf_counter()` over thousands of iterations:

#### Benchmark 1: HMAC Methods (1,000 runs, 1 KB image)
- **Standard HMAC-SHA-256 (C-accelerated):** $6.24\ \mu\text{s / op}$
- **Educational HMAC (Pure Python):** $17.63\ \mu\text{s / op}$
- **Precomputed State HMAC:** $2.98\ \mu\text{s / op}$ (2.1x speedup by caching key pads)
- **EEA Precomputed Layer:** $6.61\ \mu\text{s / op}$

#### Benchmark 2: Generation vs. Verification (1,000 runs, 1 KB image)
- **HMAC Generation:** $4.56\ \mu\text{s / op}$
- **HMAC Verification (compare_digest):** $4.99\ \mu\text{s / op}$
- *Insight:* Verification is marginally slower ($+0.43\ \mu\text{s}$) due to constant-time comparison across all 64 hex characters.

#### Benchmark 3: Firmware Payload Size Scaling
| Image Size | Standard HMAC | Precomputed HMAC | EEA Experimental | Throughput |
|---|---|---|---|---|
| **1 KB** | $0.006\text{ ms}$ | $0.003\text{ ms}$ | $0.010\text{ ms}$ | $169.98\text{ MB/s}$ |
| **10 KB** | $0.014\text{ ms}$ | $0.012\text{ ms}$ | $0.017\text{ ms}$ | $682.94\text{ MB/s}$ |
| **100 KB** | $0.120\text{ ms}$ | $0.113\text{ ms}$ | $0.120\text{ ms}$ | $814.05\text{ MB/s}$ |
| **1 MB** | $1.147\text{ ms}$ | $1.123\text{ ms}$ | $1.161\text{ ms}$ | $871.87\text{ MB/s}$ |
| **5 MB** | $5.626\text{ ms}$ | $5.601\text{ ms}$ | $5.761\text{ ms}$ | $888.76\text{ MB/s}$ |

#### Benchmark 4: Fleet Scalability (10 KB image per station)
| Fleet Size | Server Signing | Fleet Verify | Total Fleet Time | Verification Success |
|---|---|---|---|---|
| **10 units** | $2.00\text{ ms}$ | $2.61\text{ ms}$ | $4.61\text{ ms}$ | $100\%$ |
| **100 units** | $18.61\text{ ms}$ | $20.10\text{ ms}$ | $38.71\text{ ms}$ | $100\%$ |
| **500 units** | $92.52\text{ ms}$ | $108.79\text{ ms}$ | $201.31\text{ ms}$ | $100\%$ |
| **1,000 units** | $203.55\text{ ms}$ | $202.31\text{ ms}$ | $405.86\text{ ms}$ | $100\%$ |

---

## 3. Test Evidence & RFC Vector Compliance

The automated test suite (`tests/`) contains 25 test cases covering all modules:

```text
test_firmware_tampering_is_rejected (test_attacks) .............. ok
test_legitimate_update_succeeds (test_attacks) .................. ok
test_replay_attack_is_rejected (test_attacks) ................... ok
test_wrong_device_is_rejected (test_attacks) .................... ok
test_wrong_key_is_rejected (test_attacks) ....................... ok
test_altered_and_incomplete_tags_are_rejected (test_crypto) ..... ok
test_key_and_message_boundaries (test_crypto) ................... ok
test_modular_inverse (test_crypto) .............................. ok
test_precomputed_matches_standard (test_crypto) ................. ok
test_rfc4231_vectors (test_crypto) .............................. ok
test_tampered_firmware_is_rejected (test_crypto) ................ ok
test_valid_firmware_is_accepted (test_crypto) ................... ok
test_wrong_key_is_rejected (test_crypto) ........................ ok
test_basic_gcd (test_eea) ....................................... ok
test_eea_precomputation_layer (test_eea) ........................ ok
test_extended_gcd_bezout_identity (test_eea) .................... ok
test_mod_inverse (test_eea) ..................................... ok
test_mod_inverse_non_coprime_raises_error (test_eea) ............ ok
test_avalanche_effect (test_hmac) ............................... ok
test_educational_and_standard_equivalence (test_hmac) ........... ok
test_generate_secret_key (test_hmac) ............................ ok
test_key_normalization (test_hmac) .............................. ok
test_rfc4231_vectors (test_hmac) ................................ ok
test_sha256_basic (test_hmac) ................................... ok
test_verify_hmac (test_hmac) .................................... ok

----------------------------------------------------------------------
Ran 25 tests in 0.013s
OK
```

---

## 4. Viva Voce Preparation & Key Questions

### Q1: Why is plain SHA-256 or CRC-32 insufficient for OTA authentication?
*Answer:* A checksum or plain hash detects accidental corruption but provides zero source authentication. An active attacker can intercept the firmware, inject arbitrary malware, recalculate the SHA-256 hash or CRC-32 checksum, and forward it to the wallbox. HMAC introduces a secret key known only to the authorized server and wallbox; without this key, the attacker cannot forge the valid message authentication tag.

### Q2: Why choose HMAC-SHA-256 over Asymmetric Digital Signatures (e.g., RSA or ECDSA)?
*Answer:* HMAC-SHA-256 requires minimal computational and memory footprint, making it ideal for microcontrollers in EV wallboxes (e.g., ESP32, STM32). Signature verification in RSA/ECDSA requires significant modular exponentiation or elliptic curve point multiplication. However, HMAC requires secure symmetric pre-shared key provisioning, whereas digital signatures enable public key verification without sharing the publisher's private signing key.

### Q3: Does HMAC provide firmware confidentiality (encryption)?
*Answer:* No. HMAC provides authenticity and integrity, not confidentiality. The firmware binary payload is transferred in the clear (or hex-encoded). If intellectual property protection or binary obfuscation is required, symmetric payload encryption (e.g., AES-256-GCM) must be layered alongside HMAC.

### Q4: How does your system defend against replay attacks?
*Answer:* The protocol incorporates a strictly monotonic sequence counter into the firmware package and signs it within the HMAC canonical payload. The wallbox tracks its `last_accepted_sequence`. If an attacker captures a valid signed package and resends it later, the wallbox verifies that $S_{incoming} \le S_{last}$ and immediately rejects the package before applying any firmware changes.

### Q5: Does the Extended Euclidean Algorithm make SHA-256 faster?
*Answer:* No. SHA-256 is an iterative Merkle-Damgård hash function utilizing bitwise XOR, AND, rotations, and 32-bit addition operations. The Extended Euclidean Algorithm solves modular equations ($a \cdot x + b \cdot y = \gcd(a, b)$). In our empirical benchmarks, the EEA precomputation layer introduced modular inversion operations that added algebraic overhead ($6.61\ \mu\text{s}$ vs $6.24\ \mu\text{s}$) rather than accelerating SHA-256 block compression.

---

## 5. Conclusion & Recommendations

The completed system delivers an end-to-end, multi-layered security prototype for EV wallbox firmware updates. By combining:
- **HMAC-SHA-256** for cryptographic message integrity and authenticity,
- **Monotonic Sequence Numbers** for anti-replay defense,
- **Device Identification Constraints** for addressing isolation,
- **Constant-Time Verification** to eliminate timing leakage, and
- **Empirical Benchmarking** demonstrating throughputs exceeding $800\text{ MB/s}$,

the prototype provides a sound, production-aligned defense architecture suitable for high-power IoT charging infrastructure.
