/**
 * EV Wallbox Security System - TypeScript Type Definitions
 */

export type WallboxStatus = "ONLINE" | "UPDATING" | "REJECTED" | "ERROR";

export type NavTabId =
  | "pipeline"
  | "station"
  | "attacks"
  | "benchmarks"
  | "crypto"
  | "logs";

export interface FirmwareMetadata {
  version: string;
  device: string;
  release: string;
  filename: string;
  payload_sha256: string;
  size_bytes: number;
  max_current?: string;
  description?: string;
}

export interface FirmwarePackage {
  device_id: string;
  sequence: number;
  timestamp: number;
  firmware: FirmwareMetadata;
  payload_hex: string;
  hmac: string;
}

export interface WallboxState {
  device_id: string;
  status: WallboxStatus;
  current_version: string;
  last_sequence: number;
  max_current: string;
  key_preview: string;
  last_hmac?: string | null;
  last_package?: Partial<FirmwarePackage> | null;
  log: string[];
}

export type AttackType = "tamper" | "replay" | "wrong_key" | "wrong_device";

export interface ActionResponse {
  success: boolean;
  error_code?: string | null;
  message: string;
  log?: string[];
  benchmark?: BenchmarkSuiteResult;
  avalanche?: AvalancheResult;
  eea?: EEAResult;
}

export interface BenchmarkMethodTimings {
  standard_us_per_op: number;
  educational_us_per_op: number;
  precomputed_us_per_op: number;
  eea_us_per_op: number;
}

export interface BenchmarkGenVerTimings {
  generation_us_per_op: number;
  verification_us_per_op: number;
}

export interface BenchmarkSizeRow {
  size_bytes: number;
  size_label: string;
  standard_ms: number;
  precomputed_ms: number;
  eea_experimental_ms: number;
  throughput_standard_mb_s: number;
}

export interface BenchmarkFleetRow {
  device_count: number;
  server_signing_total_ms: number;
  wallbox_verify_total_ms: number;
  total_fleet_time_ms: number;
  success_rate_percent: number;
}

export interface BenchmarkSuiteResult {
  methods: BenchmarkMethodTimings;
  gen_ver: BenchmarkGenVerTimings;
  sizes: BenchmarkSizeRow[];
  fleet: BenchmarkFleetRow[];
}

export interface AvalancheResult {
  message1: string;
  message2: string;
  digest1_hex: string;
  digest2_hex: string;
  differing_bits: number;
  total_bits: number;
  percentage_flipped: number;
  bit_diff_array?: boolean[];
}

export interface EEAResult {
  a: number;
  b: number;
  gcd: number;
  x: number;
  y: number;
  inverse?: number | null;
  bezout_formula: string;
  inverse_formula?: string;
  is_coprime: boolean;
}

export interface TourStep {
  stepIndex: number;
  role: string;
  title: string;
  description: string;
  actionCmd?: string;
  actionLabel?: string;
  expectedOutcome: string;
  targetTab: NavTabId;
}

export interface ThreatScenario {
  id: AttackType;
  title: string;
  cwe: string;
  mitre: string;
  description: string;
  payloadDiff: string;
  defenseVerification: string;
}
