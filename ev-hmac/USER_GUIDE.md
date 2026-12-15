# EV Wallbox Secure OTA - User Guide

This guide explains how to run the project, demonstrate each feature, and connect
the implementation to the project statement:

> Lightweight HMAC-SHA-256 via Extended Euclidean Reductions for EV Wallboxes

The project is an educational prototype. It simulates a company update server,
an EV wallbox, authenticated firmware packages, common attacks, and performance
measurements.

## 1. What the project demonstrates

The system protects an OTA firmware update using:

1. HMAC-SHA-256 for authentication and integrity.
2. A 256-bit pre-shared secret key between the server and wallbox.
3. Canonical serialization so both sides authenticate exactly the same fields.
4. A monotonic sequence number to reject replayed or outdated packages.
5. A target device ID check to prevent cross-device delivery.
6. A SHA-256 payload checksum as a second integrity check.
7. Constant-time tag comparison using `hmac.compare_digest`.
8. An Extended Euclidean Algorithm (EEA) modular-inverse layer for experimental
   key-parameter precomputation.

The EEA layer is intentionally measured as an experiment. It does not replace
the SHA-256 compression function, and the normal OTA path uses standard
HMAC-SHA-256.

## 2. Requirements

- Python 3.10 or newer
- A terminal
- A web browser for the dashboard

The core project uses the Python standard library. `requirements.txt` lists
Streamlit as an optional dependency, but the current dashboard is served by
the built-in Python HTTP server and does not require Streamlit.

## 3. Start the dashboard

From the project root:

```bash
python3 app.py
```

Open:

```text
http://127.0.0.1:8501
```

To stop the server, press `Ctrl+C`.

The dashboard starts with:

- Device: `EV-WALLBOX-001`
- Firmware: `v1.0.0`
- Sequence: `14`
- Maximum current: `16A`
- Status: `ONLINE`

The secret key is generated randomly when the application starts or is reset.
The dashboard only shows a shortened key preview for demonstration.

## 4. Recommended teacher demonstration

Use this order because it tells the complete story from normal operation to
security failures.

### Step-by-step presentation script

Follow these actions one after another. The sequence takes approximately
5-10 minutes.

1. **Start the application.** Run `python3 app.py`, open
   `http://127.0.0.1:8501`, and show that the station is `ONLINE`.
2. **State the problem.** Explain that an EV wallbox must not install a
   modified or replayed firmware image because firmware can control the
   charging-current safety limit.
3. **Show the initial state.** Point to firmware `v1.0.0`, sequence `14`, and
   current limit `16A`. Explain that these values come from the simulated
   wallbox state, not just labels on the screen.
4. **Show the package control.** In the Overview tab, enter a version such as
   `2.2.0`, then click **Send Authentic Update**. This proves that the
   demonstration is dynamic without adding unrelated controls.
5. **Explain the successful flow.** Show the manifest, the changed KPI values,
   the pipeline verdict, and the audit log. Explain device ID, sequence, HMAC,
   payload checksum, and installation in that order.
6. **Explain EEA during Benchmarks.** Point to the EEA experimental
   precomputation summary and explain that an inverse exists only when the
   inputs are coprime.
7. **Reset the system.** Click **Reset** so the attack demonstrations start
   from a known baseline. Explain that reset generates a fresh random key.
8. **Run tampering.** Execute the tamper exploit and show the HMAC mismatch.
   The installed firmware and sequence must remain unchanged.
9. **Run the legitimate update again if needed, then replay.** First accept an
   update so the sequence advances; then run the replay exploit and show that
   the stale sequence is rejected.
10. **Run wrong-key and wrong-device attacks.** Show that an unauthorized HMAC
    and a package for another device are both rejected.
11. **Run Benchmarks.** Explain that the timings are empirical and
    environment-dependent. Compare standard HMAC, educational HMAC,
    precomputed state, and the EEA experimental layer.
12. **Close with limitations.** Explain secure key storage, persistent
    counters, secure boot, authenticated transport, and real microcontroller
    measurements as production requirements.

### Step 1: Explain the Overview / Pipeline tab

Point out that an OTA package contains:

- Firmware metadata
- Firmware payload
- Target device ID
- Sequence number
- Timestamp
- HMAC-SHA-256 tag

Explain that the wallbox does not install immediately. It first checks the
address, sequence, HMAC, and payload checksum.

### Step 2: Run a legitimate update

In the Overview tab, run the legitimate firmware update.

Expected result:

- The package is accepted.
- Firmware changes from `v1.0.0` to `v2.0.0`.
- Sequence changes from `14` to `15`.
- The audit log shows successful HMAC, checksum, sequence, and installation
  messages.

### Step 3: Demonstrate attacks

Open the Threat Lab and run each attack:

| Attack | Expected result | Defense |
|---|---|---|
| Firmware tampering | Rejected | HMAC no longer matches the modified package |
| Replay | Rejected | Incoming sequence is not greater than the last accepted sequence |
| Wrong key | Rejected | Attacker cannot create a valid tag with another key |
| Wrong device | Rejected | Package device ID does not match the receiving wallbox |

After an attack, the wallbox should keep its installed firmware and remain
`ONLINE`. The audit log records the reason for rejection.

Use **Reset** before repeating the full sequence from the initial state.

The Station tab is read-only telemetry. It shows the installed firmware,
sequence counter, device ID, current limit, key preview, and security checks.
Use the Overview tab's single update control to send a firmware package; the
removed Station deploy control performed the same action.

An attack showing `Rejected`, `REPLAY_DETECTED`, `WRONG_KEY`, or `WRONG_DEVICE`
is a successful security result. It means the wallbox correctly blocked the
attack; it is not a software failure. If the manifest shows
`EV-WALLBOX-999`, the last action was the wrong-device demonstration.

### Dynamic demonstration value

The authentic update controls accept:

- Any non-empty demonstration version, such as `2.1.0` or `2.2.0`.

The selected version is sent to the backend, included in the generated
firmware metadata, authenticated by HMAC, and reflected in the KPI cards and
manifest after a successful update. This lets you demonstrate that the UI is
connected to the OTA state machine rather than presenting a fixed animation.

The attack scenarios intentionally use fixed attack setups so that each
security result is reproducible. The EEA inputs are directly editable and
recalculate from the values entered by the presenter.

### Step 4: Explain EEA in the benchmark context

The benchmark page explains the Extended Euclidean Algorithm as part of the
experimental optimization layer.

For example:

```text
35 * (-1) + 12 * 3 = 1
35^-1 mod 12 = 11
```

The inverse exists only when `gcd(a, m) = 1`. If the inputs are not coprime, the
dashboard reports that no modular inverse exists.

### Step 5: Run benchmarks

Open Benchmarks and start the benchmark suite. It measures:

- Standard HMAC-SHA-256
- Explicit educational HMAC construction
- HMAC with cached inner and outer hash states
- Experimental EEA-derived-key authentication
- HMAC generation versus verification
- Payload sizes from 1 KB to 5 MB
- Simulated fleets of 10, 100, 500, and 1,000 wallboxes

Do not present the displayed timings as universal hardware guarantees. They
depend on the computer, Python version, system load, and benchmark settings.

### Step 6: Show the audit log

Open Live Hardware Logs. Use the filters to show:

- Valid operations
- Warnings such as replay detection
- Alerts such as HMAC mismatch or wrong device

This connects the cryptographic result to an operational wallbox response.

## 5. Command-line demonstrations

### Run the compact crypto demonstration

```bash
python3 demo.py
```

This demonstrates:

- SHA-256 payload hashing and HMAC-SHA-256
- Standard and educational HMAC agreement
- Acceptance of authentic firmware
- Rejection of modified firmware
- Rejection of a wrong key
- Rejection of an altered tag
- Agreement with precomputed HMAC state
- An EEA modular-inverse check

### Run the automated tests

```bash
python3 -m unittest discover -s tests -q
```

The tests cover HMAC vectors and key boundaries, EEA identities and inverse
failures, legitimate updates, tampering, replay, wrong-key, and wrong-device
scenarios.

### Run the complete benchmark suite

```bash
python3 benchmarks/benchmark.py
```

This is the same benchmark family used by the dashboard API. A smaller
standalone comparison is also available:

```bash
python3 benchmark.py
```

### Run the interactive CLI

```bash
python3 app.py --cli
```

The CLI provides options for legitimate updates, attack simulations,
benchmarks, starting the web dashboard, and resetting the wallbox.

## 6. Suggested explanation of one update

Use this short sequence during the presentation:

1. The server creates firmware metadata and a payload.
2. The server assigns the next sequence number.
3. The server serializes the signed fields deterministically.
4. The server computes `HMAC-SHA-256(shared_key, canonical_package)`.
5. The package is sent to the wallbox.
6. The wallbox verifies the target device ID.
7. The wallbox requires `incoming_sequence > last_sequence`.
8. The wallbox recomputes and compares the HMAC in constant time.
9. The wallbox verifies the payload SHA-256 checksum.
10. Only then does it install the firmware and update its state.

## 7. Important caveats to mention

These are deliberate prototype limitations, not hidden claims:

- The project simulates a wallbox; it does not control real charging hardware.
- The server and wallbox share a symmetric key. A production design needs
  secure provisioning, protected key storage, rotation, and recovery.
- The built-in HTTP server is for local demonstration. Production OTA requires
  authenticated transport, authorization, secure boot, signed manifests, and
  robust rollback/recovery.
- The EEA layer derives an experimental HMAC key from a modular inverse. It is
  not a proof that EEA accelerates SHA-256. Benchmarks must be reported
  honestly, including any overhead.
- Sequence counters are held in process memory in this prototype. A real device
  needs non-volatile, rollback-resistant storage.
- The sample application generates placeholder firmware payloads in memory.
  It is not a complete binary image distribution service.
- Benchmark values are environment-dependent and should be rerun on the target
  microcontroller before making hardware performance claims.
- The `crypto/` package powers the main dashboard and protocol. The
  `ev_hmac/` package is a smaller, separately testable educational API used by
  `demo.py` and the standalone benchmark.

## 8. Reset and troubleshooting

If the dashboard appears stale:

1. Confirm `python3 app.py` is running.
2. Refresh `http://127.0.0.1:8501`.
3. Click **Reset** to create a fresh key and baseline state.

If an update is rejected after a previous successful update, this is usually
expected: the sequence number may be old or reused. Reset the simulation before
repeating the demonstration.
