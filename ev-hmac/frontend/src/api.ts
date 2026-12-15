/**
 * EV Wallbox Security API Client (TypeScript)
 */

import {
  ActionResponse,
  AttackType,
  AvalancheResult,
  EEAResult,
  WallboxState,
} from "./types";

const API_BASE = "";

export async function fetchState(): Promise<WallboxState> {
  const res = await fetch(`${API_BASE}/api/state`);
  if (!res.ok) {
    throw new Error(`Failed to fetch state: ${res.statusText}`);
  }
  return res.json();
}

export async function sendLegitimateUpdate(
  version: string = "2.0.0"
): Promise<ActionResponse> {
  const res = await fetch(
    `${API_BASE}/api/action?cmd=update&version=${encodeURIComponent(version)}`
  );
  return res.json();
}

export async function simulateAttack(type: AttackType): Promise<ActionResponse> {
  const res = await fetch(`${API_BASE}/api/action?cmd=${type}`);
  return res.json();
}

export async function resetSystem(): Promise<ActionResponse> {
  const res = await fetch(`${API_BASE}/api/action?cmd=reset`);
  return res.json();
}

export async function runBenchmarks(): Promise<ActionResponse> {
  const res = await fetch(`${API_BASE}/api/action?cmd=benchmark`);
  return res.json();
}

export async function analyzeAvalanche(
  msg1: string,
  msg2: string
): Promise<AvalancheResult> {
  const res = await fetch(
    `${API_BASE}/api/crypto/avalanche?m1=${encodeURIComponent(
      msg1
    )}&m2=${encodeURIComponent(msg2)}`
  );
  const data = await res.json();
  return data.avalanche;
}

export async function computeEEA(a: number, b: number): Promise<EEAResult> {
  const res = await fetch(
    `${API_BASE}/api/crypto/eea?a=${encodeURIComponent(a)}&b=${encodeURIComponent(b)}`
  );
  const data = await res.json();
  return data.eea;
}
