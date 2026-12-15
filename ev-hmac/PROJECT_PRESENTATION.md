# EV Wallbox Secure OTA - Presentation Notes

## 1. One-minute introduction

Our project addresses the security of over-the-air firmware updates for
low-cost residential EV wallboxes. A wallbox controls safety-critical behavior,
including charging-current limits, so accepting modified firmware could create
electrical and operational risks.

We designed a prototype in which an EV company server creates an authenticated
firmware package and a wallbox verifies it before installation. The core
primitive is HMAC-SHA-256. We also implemented an Extended Euclidean Algorithm
modular-inverse precomputation layer and measured whether it improves the
authentication workflow.

The important engineering result is that EEA can precompute modular parameters,
but it does not remove SHA-256 compression work. Therefore, the project treats
the EEA technique as an experimental optimization layer and reports its
performance honestly instead of claiming an unsupported speedup.

## 2. Problem statement and objectives

### Problem

An attacker may intercept an OTA package and:

- Change the firmware payload.
- Replay an older valid update.
- Forge a tag with an unauthorized key.
- Send a package to the wrong wallbox.

The wallbox must reject these packages before installation.

### Objectives

1. Implement HMAC-SHA-256 for firmware authentication.
2. Implement EEA, Bezout coefficients, and modular inverses.
4. Evaluate EEA-based precomputation experimentally.
5. Simulate an OTA server and wallbox verification state machine.
6. Demonstrate and test the main attacks.
7. Measure performance across implementations, payload sizes, and fleet sizes.
8. Provide an interactive dashboard for explanation and demonstration.

## 3. System architecture

```text
Company Server
     |
     | firmware metadata + payload + device ID + sequence
     | HMAC-SHA-256(shared secret, canonical package)
     v
OTA Package
     |
     v
Wallbox Verification Pipeline
     |
     +--> Device ID check
     +--> Monotonic sequence check
     +--> HMAC-SHA-256 verification
     +--> Payload SHA-256 checksum check
     +--> Install only after every check succeeds
```

The five project areas are:

| Area | Main implementation |
|---|---|
| Cryptography | `crypto/sha256_module.py`, `crypto/hmac_module.py` |
| EEA | `crypto/eea_module.py` |
| Wallbox and protocol | `wallbox/protocol.py`, `wallbox/charger.py` |
| Attacks | `attacks/` |
| Benchmarks | `benchmarks/benchmark.py` |

The dashboard and API controller are in `app.py` and `web/`.

## 4. Cryptographic design

### 4.1 HMAC-SHA-256

The implemented HMAC construction is:

```text
HMAC(K, m) = H((K' XOR opad) || H((K' XOR ipad) || m))
```

Where:

- `H` is SHA-256.
- `K'` is the key normalized to SHA-256's 64-byte block size.
- `ipad` is the byte `0x36`.
- `opad` is the byte `0x5C`.
- `||` means concatenation.

Keys longer than 64 bytes are first hashed. Shorter keys are zero-padded.
The result is a 32-byte, 256-bit authentication tag.

The project includes:

- Standard HMAC using Python's `hmac` module.
- An educational implementation that exposes the inner and outer pad process.
- A precomputed-state implementation that caches the fixed key-dependent hash
  states for repeated messages.

### 4.2 Why HMAC instead of an unkeyed hash?

SHA-256 alone proves only that data produces a digest. Anyone who can modify
the data could also calculate a new digest. HMAC adds a secret key, so an
attacker without the shared key cannot generate a valid tag.

### 4.3 Constant-time verification

The verifier uses `hmac.compare_digest` instead of a normal early-exit string
comparison. This reduces timing information that could reveal how many tag
characters matched.

## 5. Extended Euclidean Algorithm

The EEA returns values satisfying Bezout's identity:

```text
a*x + b*y = gcd(a, b)
```

If `gcd(a, m) = 1`, the coefficient `x` gives the modular inverse:

```text
(a * x) mod m = 1
```

For example:

```text
35 * (-1) + 12 * 3 = 1
35^-1 mod 12 = 11
```

The experimental `EEAPrecomputationLayer`:

1. Takes a base key and a modulus.
2. Computes the inverse of a multiplier using EEA.
3. Encodes the inverse.
4. Hashes `base_key || inverse_bytes` to derive an experimental subkey.
5. Caches the parameter for reuse.
6. Uses that derived key for HMAC authentication.

### Critical interpretation

This derived-key workflow is useful for evaluating the problem's proposed
precomputation idea, but it is not the same as optimizing SHA-256's block
compression. The main wallbox OTA flow uses the normal shared-key HMAC path.
The benchmark compares both paths so the result can be evaluated scientifically.

## 6. OTA protocol

The server creates a package containing:

```text
firmware metadata
payload_hex
sequence
device_id
timestamp
hmac
```

The HMAC covers the metadata, payload, sequence, device ID, and timestamp. The
HMAC field itself is excluded while calculating the tag. Fields are serialized
as sorted JSON so the sender and receiver compute the same bytes.

The wallbox verifies in this order:

1. **Device ID:** reject packages addressed to another station.
2. **Sequence:** require the incoming sequence to be greater than the last
   accepted sequence.
3. **HMAC:** recompute the tag using the shared secret and compare it safely.
4. **Payload digest:** decode the payload and compare its SHA-256 digest with
   the signed metadata.
5. **Installation:** update version, sequence, and current limit only after
   all checks pass.

This ordering makes the state transition easy to explain: invalid packages do
not become installed firmware.

## 7. Threat model and results

| Threat | What the attacker changes | Expected result |
|---|---|---|
| Tampering | Payload bytes while keeping the old tag | HMAC mismatch; reject |
| Replay | Reuses an already accepted sequence | Sequence check; reject |
| Wrong key | Creates a tag with an attacker-controlled key | HMAC mismatch; reject |
| Wrong device | Changes the target device ID | Address check; reject |
| Payload corruption | Breaks payload encoding or checksum | Decode/checksum failure; reject |

The automated tests verify:

- A legitimate update is accepted.
- Firmware tampering is rejected without changing version or sequence.
- A replay is rejected after the original package is accepted.
- A wrong-key package is rejected.
- A package delivered to another device is rejected.
- HMAC and EEA behavior is tested separately.

## 8. Benchmark methodology

The benchmark suite uses `time.perf_counter()` and reports average time per
operation. It measures:

1. Four authentication approaches on a 1 KB payload over 1,000 iterations.
2. HMAC generation versus verification.
3. Payload sizes of 1 KB, 10 KB, 100 KB, 1 MB, and 5 MB.
4. Fleet sizes of 10, 100, 500, and 1,000 wallboxes.

The benchmark compares:

- Standard HMAC.
- Educational HMAC.
- Precomputed inner/outer HMAC states.
- EEA-derived-key authentication.

### How to state the result

Say:

> Precomputation can avoid repeated fixed key-pad setup, while EEA can cache
> modular parameters. However, SHA-256 still processes the message, and the EEA
> layer adds modular arithmetic and key-derivation work. The measured result is
> therefore an empirical comparison, not a universal claim of acceleration.

Do not say that EEA mathematically makes SHA-256 faster unless a controlled
target-hardware measurement proves that claim.

## 9. Dashboard walkthrough

Run:

```bash
python3 app.py
```

Then open `http://127.0.0.1:8501`.

Recommended order:

1. **Overview / Pipeline:** show the normal package flow.
2. **Legitimate update:** show `v1.0.0 -> v2.0.0` and sequence `14 -> 15`.
3. **Threat Lab:** run tamper, replay, wrong-key, and wrong-device tests.
4. **Benchmarks:** show the EEA experimental precomputation comparison.
5. **Benchmarks:** run measurements and explain environment dependence.
6. **Live Hardware Logs:** show accepted and rejected audit events.
7. **Reset:** restore a fresh baseline before repeating the demo.

## 10. Exact step-by-step teacher demonstration

1. Start the server with `python3 app.py` and open the local dashboard.
2. Identify the initial state: `ONLINE`, firmware `v1.0.0`, sequence `14`,
   and current limit `16A`.
3. Explain that these values are live state from the Python controller.
4. In the Overview action deck, change the firmware version to `2.2.0`.
5. Click **Send Authentic Update**.
6. Point out that the dashboard now shows the selected version, the sequence
   advances to `15`, and the manifest contains the signed package fields.
7. Explain the pipeline in order: device ID, sequence, HMAC, payload checksum,
   and installation.
8. In Benchmarks, explain the EEA precomputation summary and show that the
   EEA-derived method is measured against standard and cached-state HMAC.
10. Click **Reset** before attack testing.
11. Execute firmware tampering and show HMAC rejection.
12. Send one authentic update, then execute replay and show stale-sequence
   rejection.
13. Execute wrong-key and wrong-device attacks and show their audit messages.
14. Run the benchmark suite and explain why results depend on hardware and
   benchmark conditions.
15. End with production caveats: secure key storage, persistent counters,
   secure boot, transport security, rollback recovery, and real MCU tests.

The update version is a live input. The server receives it, creates new
metadata, signs the canonical package, and the wallbox updates only after
verification. The attack fixtures remain controlled so their security outcomes
are deterministic.

When an attack produces `REPLAY_DETECTED`, `TAMPERING_OR_WRONG_KEY`, or
`WRONG_DEVICE`, that is the expected successful defense result. The UI labels
it **Attack Blocked** to distinguish a blocked threat from an application
error. If the manifest shows `EV-WALLBOX-999`, the wrong-device test was the
last action; reset before showing a clean package.

## 11. Verification commands

```bash
# Compact end-to-end cryptography demonstration
python3 demo.py

# Complete automated test suite
python3 -m unittest discover -s tests -q

# Full benchmark suite
python3 benchmarks/benchmark.py

# Smaller CSV-style benchmark
python3 benchmark.py

# Interactive CLI
python3 app.py --cli
```

The expected automated test result is currently 25 passing tests.

## 12. Caveats and production improvements

This is a security research and teaching prototype, not a production OTA
implementation. The following limitations should be stated proactively:

### Key management

The shared key is generated in application memory and stored in ordinary
Python objects. A production charger needs secure manufacturing provisioning,
hardware-backed storage, rotation, revocation, and recovery.

### Transport and boot trust

The local dashboard uses Python's built-in HTTP server. A production system
needs authenticated transport, server authorization, certificate management,
secure boot, anti-rollback enforcement at boot, and signed release policy.

### Persistence

The sequence counter is held in memory. A restart resets the prototype state.
A real wallbox needs rollback-resistant non-volatile storage and protection
against power loss during an update.

### Symmetric authentication scope

HMAC provides authentication to parties holding the same secret. It does not
provide public verifiability or non-repudiation. A production fleet may use
release signing with an asymmetric key, while retaining device-specific
authentication where appropriate.

### EEA scope

The EEA layer is an experimental derived-key mechanism. It is not currently
plugged into the normal dashboard OTA verification path, and it has not been
proven to reduce total cost on a specific microcontroller.

### Firmware safety

The prototype validates metadata, authentication, and integrity. It does not
implement a real bootloader, memory isolation, hardware watchdog strategy,
power-fail recovery, or binary compatibility checks.

### Benchmark scope

Python timings on a development computer cannot certify performance on a
microcontroller. Final claims must be measured on the intended MCU with
representative firmware, compiler settings, energy limits, and memory limits.

## 13. Closing statement

The strongest conclusion is:

> The project demonstrates a complete authenticated OTA verification pipeline
> for an EV wallbox prototype. HMAC-SHA-256 protects authenticity and
> integrity, sequence counters mitigate replay, EEA provides an experimentally
> measurable modular precomputation layer, and the attack and benchmark suites
> show both the security behavior and the practical trade-offs.
