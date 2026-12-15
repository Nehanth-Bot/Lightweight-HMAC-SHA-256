"""Replay Attack Simulation.

Attacker and security testing.
Demonstrates replaying an authentic older firmware update packet.
Without replay protection (sequence number or nonce), an attacker could
downgrade firmware or re-trigger past state changes.
"""

from __future__ import annotations

import copy


def create_replay_attack(package: dict, old_sequence: int | None = None) -> dict:
    """Simulate a replay attack using an intercepted authentic update package.
    
    The attacker captures a genuine past packet (with valid HMAC) and replays it
    later without modifying anything, or with an older sequence number.
    """
    replayed_package = copy.deepcopy(package)
    if old_sequence is not None:
        replayed_package["sequence"] = old_sequence
    # HMAC and payload are left completely intact from the captured genuine packet!
    return replayed_package
