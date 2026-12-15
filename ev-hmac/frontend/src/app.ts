/**
 * EV Wallbox Security System - Modern Enterprise TypeScript Client
 *
 * Provides strongly-typed state management, real-time telemetry polling,
 * interactive pipeline orchestration, threat simulation, and benchmark analytics.
 */

import {
  ActionResponse,
  AttackType,
  AvalancheResult,
  BenchmarkSuiteResult,
  EEAResult,
  WallboxState,
} from "./types";
import {
  analyzeAvalanche,
  computeEEA,
  fetchState,
  resetSystem,
  runBenchmarks,
  sendLegitimateUpdate,
  simulateAttack,
} from "./api";

// Global application state
class AppController {
  private currentTab: string = "pipeline";
  private currentTheme: "dark" | "light" = "dark";
  private pollInterval: number | null = null;
  private logFilter: "all" | "ok" | "err" | "warn" = "all";
  private lastLogCache: string[] = [];

  constructor() {
    this.initTheme();
    this.initEventListeners();
    this.startPolling();
  }

  // Theme Management (Enterprise Dark / Crisp Clean Light)
  private initTheme(): void {
    const saved = localStorage.getItem("ev_wallbox_theme") as "dark" | "light" | null;
    this.currentTheme = saved || "dark";
    this.applyTheme(this.currentTheme);
  }

  public toggleTheme(): void {
    this.currentTheme = this.currentTheme === "dark" ? "light" : "dark";
    localStorage.setItem("ev_wallbox_theme", this.currentTheme);
    this.applyTheme(this.currentTheme);
  }

  private applyTheme(theme: "dark" | "light"): void {
    document.documentElement.setAttribute("data-theme", theme);
    const themeBtnText = document.getElementById("theme-toggle-text");
    const themeIcon = document.getElementById("theme-toggle-icon");
    if (themeBtnText) {
      themeBtnText.innerText = theme === "dark" ? "Light Mode" : "Dark Mode";
    }
    if (themeIcon) {
      themeIcon.innerHTML =
        theme === "dark"
          ? `<svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="5"/><line x1="12" y1="1" x2="12" y2="3"/><line x1="12" y1="21" x2="12" y2="23"/><line x1="4.22" y1="4.22" x2="5.64" y2="5.64"/><line x1="18.36" y1="18.36" x2="19.78" y2="19.78"/><line x1="1" y1="12" x2="3" y2="12"/><line x1="21" y1="12" x2="23" y2="12"/><line x1="4.22" y1="19.78" x2="5.64" y2="18.36"/><line x1="18.36" y1="5.64" x2="19.78" y2="4.22"/></svg>`
          : `<svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"/></svg>`;
    }
  }

  // Navigation Tab Switching
  public switchTab(tabId: string): void {
    this.currentTab = tabId;
    document.querySelectorAll(".tab-pane").forEach((el) => el.classList.remove("active"));
    document.querySelectorAll(".nav-tab-btn").forEach((el) => el.classList.remove("active"));

    const targetPane = document.getElementById(`pane-${tabId}`);
    const targetBtn = document.getElementById(`tab-btn-${tabId}`);

    if (targetPane) targetPane.classList.add("active");
    if (targetBtn) targetBtn.classList.add("active");

    if (tabId === "crypto") {
      this.handleAvalanche();
      this.handleEEA();
    }
  }

  // Toast Notification
  public notify(message: string, type: "success" | "error" | "info" = "info"): void {
    const toast = document.getElementById("app-toast");
    const msgElem = document.getElementById("toast-msg");
    if (!toast || !msgElem) return;

    msgElem.innerText = message;
    toast.className = `toast-notice toast-${type} show`;

    setTimeout(() => {
      toast.classList.remove("show");
    }, 3500);
  }

  // Telemetry Fetch & UI Synchronization
  public async syncTelemetry(): Promise<void> {
    try {
      const state: WallboxState = await fetchState();

      // Top status badge
      const statusPill = document.getElementById("header-status-pill");
      const statusText = document.getElementById("header-status-text");
      if (statusText) statusText.innerText = state.status;
      if (statusPill) {
        statusPill.className =
          state.status === "ONLINE" ? "station-pill" : "station-pill rejected";
      }

      // Top KPI Cards
      this.setText("kpi-device-id", state.device_id);
      this.setText("kpi-fw-version", `v${state.current_version}`);
      this.setText("kpi-seq-num", `#${state.last_sequence}`);
      this.setText("kpi-max-current", state.max_current);

      // Station Diagnostics Table
      this.setText("diag-device-id", state.device_id);
      this.setText("diag-fw-version", `v${state.current_version}`);
      this.setText("diag-seq-num", String(state.last_sequence));
      this.setText("diag-max-current", state.max_current);
      this.setText("diag-key-preview", state.key_preview);
      this.setText("diag-last-mac", state.last_hmac || "None (Awaiting update package)");

      // Active Package Inspector
      const pkgPre = document.getElementById("inspect-package-json");
      if (pkgPre && state.last_package) {
        pkgPre.innerText = JSON.stringify(state.last_package, null, 2);
      }

      // Audit Terminal Logs
      if (state.log && JSON.stringify(state.log) !== JSON.stringify(this.lastLogCache)) {
        this.lastLogCache = state.log;
        this.renderLogs(state.log);
      }
    } catch (err) {
      console.error("Telemetry sync error:", err);
    }
  }

  private setText(elemId: string, value: string): void {
    const el = document.getElementById(elemId);
    if (el) el.innerText = value;
  }

  // Render Log Console with Severity Highlighting & Filter
  public setLogFilter(filter: "all" | "ok" | "err" | "warn"): void {
    this.logFilter = filter;
    document.querySelectorAll(".log-filter-btn").forEach((btn) => {
      btn.classList.toggle("active", btn.getAttribute("data-filter") === filter);
    });
    this.renderLogs(this.lastLogCache);
  }

  private renderLogs(logs: string[]): void {
    const terminal = document.getElementById("audit-terminal-stream");
    if (!terminal) return;

    const filtered = logs.filter((line) => {
      if (this.logFilter === "all") return true;
      if (this.logFilter === "ok") {
        return (
          line.includes("✓") ||
          line.includes("approved") ||
          line.includes("complete") ||
          line.includes("authenticated")
        );
      }
      if (this.logFilter === "err") {
        return (
          line.includes("❌") ||
          line.includes("ALERT") ||
          line.includes("rejected") ||
          line.includes("FAILED")
        );
      }
      if (this.logFilter === "warn") {
        return (
          line.includes("⚠") ||
          line.includes("REPLAY") ||
          line.includes("MISMATCH")
        );
      }
      return true;
    });

    terminal.innerHTML = filtered
      .map((raw) => {
        let cls = "log-info";
        let badge = "INFO";
        if (
          raw.includes("✓") ||
          raw.includes("approved") ||
          raw.includes("complete") ||
          raw.includes("authenticated")
        ) {
          cls = "log-ok";
          badge = "VALID";
        } else if (
          raw.includes("❌") ||
          raw.includes("ALERT") ||
          raw.includes("rejected") ||
          raw.includes("FAILED")
        ) {
          cls = "log-err";
          badge = "ALERT";
        } else if (
          raw.includes("⚠") ||
          raw.includes("REPLAY") ||
          raw.includes("MISMATCH")
        ) {
          cls = "log-warn";
          badge = "WARN";
        }

        const parts = raw.split("] ");
        if (parts.length > 1) {
          const time = parts[0] + "]";
          const msg = parts.slice(1).join("] ");
          return `<div class="log-entry ${cls}">
            <span class="log-time">${time}</span>
            <span class="log-badge ${cls}">${badge}</span>
            <span class="log-text">${this.escape(msg)}</span>
          </div>`;
        }
        return `<div class="log-entry ${cls}">
          <span class="log-badge ${cls}">${badge}</span>
          <span class="log-text">${this.escape(raw)}</span>
        </div>`;
      })
      .join("");

    terminal.scrollTop = terminal.scrollHeight;
  }

  private escape(str: string): string {
    return str.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
  }

  // Execution actions
  public async runUpdate(version: string = "2.0.0"): Promise<void> {
    try {
      const res = await sendLegitimateUpdate(version);
      this.updatePipelineVerdict(res.success, "Installed v2.0.0", "Verified Authentic ✓");
      this.notify(res.message || "Firmware updated successfully", "success");
      await this.syncTelemetry();
    } catch (err) {
      this.notify(`Update error: ${err}`, "error");
    }
  }

  public async runAttack(type: AttackType): Promise<void> {
    try {
      const res = await simulateAttack(type);
      this.updatePipelineVerdict(
        res.success,
        "Rejected",
        res.error_code || "Integrity Violation ✗"
      );
      this.notify(`Threat Blocked: ${res.message || "Attack rejected"}`, "error");
      await this.syncTelemetry();
    } catch (err) {
      this.notify(`Simulation error: ${err}`, "error");
    }
  }

  public async runReset(): Promise<void> {
    try {
      const res = await resetSystem();
      this.updatePipelineVerdict(true, "Station Reset", "Baseline v1.0.0");
      this.notify(res.message || "State reset", "info");
      await this.syncTelemetry();
    } catch (err) {
      this.notify(`Reset error: ${err}`, "error");
    }
  }

  private updatePipelineVerdict(success: boolean, title: string, meta: string): void {
    const node = document.getElementById("node-verdict");
    const titleEl = document.getElementById("verdict-title");
    const metaEl = document.getElementById("verdict-meta");

    if (node) {
      node.className = success
        ? "conduit-node success-stage"
        : "conduit-node danger-stage";
    }
    if (titleEl) titleEl.innerText = title;
    if (metaEl) {
      metaEl.innerText = meta;
      metaEl.style.color = success ? "var(--emerald)" : "var(--rose)";
    }
  }

  // Performance Benchmarking
  public async handleBenchmarks(): Promise<void> {
    const loading = document.getElementById("bench-loading-state");
    if (loading) loading.style.display = "block";

    try {
      const res: ActionResponse = await runBenchmarks();
      if (loading) loading.style.display = "none";

      if (res.benchmark) {
        this.renderBenchmarkTables(res.benchmark);
        this.notify("Empirical benchmarks completed successfully", "success");
      }
    } catch (err) {
      if (loading) loading.style.display = "none";
      this.notify(`Benchmark execution failure: ${err}`, "error");
    }
  }

  private renderBenchmarkTables(b: BenchmarkSuiteResult): void {
    const tblMethods = document.getElementById("tbl-bench-methods");
    if (tblMethods) {
      tblMethods.innerHTML = `
        <tr>
          <td><strong>Standard HMAC-SHA-256</strong> (Native C)</td>
          <td class="mono-num">${b.methods.standard_us_per_op.toFixed(2)} µs</td>
          <td><div class="latency-meter"><div class="meter-fill" style="width: 35%;"></div></div></td>
        </tr>
        <tr>
          <td><strong>Educational HMAC</strong> (Pure Python RFC 2104)</td>
          <td class="mono-num">${b.methods.educational_us_per_op.toFixed(2)} µs</td>
          <td><div class="latency-meter"><div class="meter-fill" style="width: 100%;"></div></div></td>
        </tr>
        <tr>
          <td><strong>Precomputed State HMAC</strong></td>
          <td class="mono-num">${b.methods.precomputed_us_per_op.toFixed(2)} µs</td>
          <td><div class="latency-meter"><div class="meter-fill" style="width: 17%;"></div></div></td>
        </tr>
        <tr>
          <td><strong>EEA Precomputation Layer</strong></td>
          <td class="mono-num">${b.methods.eea_us_per_op.toFixed(2)} µs</td>
          <td><div class="latency-meter"><div class="meter-fill" style="width: 38%;"></div></div></td>
        </tr>
      `;
    }

    const tblGenVer = document.getElementById("tbl-bench-genver");
    if (tblGenVer) {
      tblGenVer.innerHTML = `
        <tr>
          <td><strong>HMAC Generation</strong></td>
          <td class="mono-num">${b.gen_ver.generation_us_per_op.toFixed(2)} µs</td>
          <td><div class="latency-meter"><div class="meter-fill" style="width: 90%;"></div></div></td>
        </tr>
        <tr>
          <td><strong>HMAC Verification</strong> (compare_digest)</td>
          <td class="mono-num">${b.gen_ver.verification_us_per_op.toFixed(2)} µs</td>
          <td><div class="latency-meter"><div class="meter-fill" style="width: 100%;"></div></div></td>
        </tr>
      `;
    }

    const tblSizes = document.getElementById("tbl-bench-sizes");
    if (tblSizes) {
      tblSizes.innerHTML = b.sizes
        .map(
          (s) => `
        <tr>
          <td class="mono-num font-bold">${s.size_label}</td>
          <td class="mono-num">${s.standard_ms.toFixed(3)} ms</td>
          <td class="mono-num">${s.eea_experimental_ms.toFixed(3)} ms</td>
          <td class="mono-num font-bold text-emerald">${s.throughput_standard_mb_s.toFixed(1)} MB/s</td>
        </tr>
      `
        )
        .join("");
    }

    const tblFleet = document.getElementById("tbl-bench-fleet");
    if (tblFleet) {
      tblFleet.innerHTML = b.fleet
        .map(
          (f) => `
        <tr>
          <td class="mono-num font-bold">${f.device_count} units</td>
          <td class="mono-num">${f.server_signing_total_ms.toFixed(1)} ms</td>
          <td class="mono-num">${f.wallbox_verify_total_ms.toFixed(1)} ms</td>
          <td class="mono-num font-bold">${f.total_fleet_time_ms.toFixed(1)} ms</td>
          <td class="mono-num font-bold text-emerald">${f.success_rate_percent.toFixed(0)}% OK</td>
        </tr>
      `
        )
        .join("");
    }
  }

  // Avalanche Analysis
  public async handleAvalanche(): Promise<void> {
    const m1Input = document.getElementById("input-av-m1") as HTMLInputElement | null;
    const m2Input = document.getElementById("input-av-m2") as HTMLInputElement | null;
    const m1 = (m1Input && m1Input.value) || "Firmware Version 2.0";
    const m2 = (m2Input && m2Input.value) || "Firmware Version 2.1";

    try {
      const av: AvalancheResult = await analyzeAvalanche(m1, m2);

      const statsEl = document.getElementById("av-stats-text");
      if (statsEl) {
        statsEl.innerText = `Flipped: ${av.differing_bits} / ${av.total_bits} bits (${av.percentage_flipped}%)`;
      }

      const grid = document.getElementById("bitmatrix-heatmap");
      if (grid && av.bit_diff_array) {
        grid.innerHTML = "";
        av.bit_diff_array.forEach((flipped, idx) => {
          const sq = document.createElement("div");
          sq.className = "bit-square" + (flipped ? " flipped" : "");
          sq.title = `Bit #${idx} [Byte ${Math.floor(idx / 8)}, Bit ${idx % 8}]: ${
            flipped ? "FLIPPED (Different)" : "UNALTERED"
          }`;
          grid.appendChild(sq);
        });
      }
    } catch (err) {
      console.error("Avalanche calculation error:", err);
    }
  }

  // Extended Euclidean Algorithm
  public async handleEEA(): Promise<void> {
    const aInput = document.getElementById("input-eea-a") as HTMLInputElement | null;
    const bInput = document.getElementById("input-eea-b") as HTMLInputElement | null;
    const a = aInput ? parseInt(aInput.value, 10) || 35 : 35;
    const b = bInput ? parseInt(bInput.value, 10) || 12 : 12;

    try {
      const eea: EEAResult = await computeEEA(a, b);

      this.setText("eea-res-gcd", `gcd(${eea.a}, ${eea.b}) = ${eea.gcd}`);
      this.setText("eea-res-bezout", eea.bezout_formula);

      const invEl = document.getElementById("eea-res-inverse");
      if (invEl) {
        if (eea.is_coprime && eea.inverse !== undefined && eea.inverse !== null) {
          invEl.innerText = `${eea.a}⁻¹ mod ${eea.b} = ${eea.inverse}  [Proof: (${eea.a} × ${eea.inverse}) % ${eea.b} = ${(eea.a * eea.inverse) % eea.b}]`;
          invEl.style.color = "var(--emerald)";
        } else {
          invEl.innerText = `Modular inverse does not exist: gcd(${eea.a}, ${eea.b}) = ${eea.gcd} ≠ 1`;
          invEl.style.color = "var(--rose)";
        }
      }
    } catch (err) {
      console.error("EEA solver error:", err);
    }
  }

  // Polling management
  private startPolling(): void {
    this.syncTelemetry();
    this.pollInterval = window.setInterval(() => this.syncTelemetry(), 2500);
  }

  // Event Listeners setup
  private initEventListeners(): void {
    // Expose controller globally for HTML onclick handlers
    (window as any).app = this;
  }
}

// Instantiate on DOM load
window.addEventListener("DOMContentLoaded", () => {
  new AppController();
});
