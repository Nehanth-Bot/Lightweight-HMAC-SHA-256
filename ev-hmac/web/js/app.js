// frontend/src/api.ts
var API_BASE = "";
async function fetchState() {
  const res = await fetch(`${API_BASE}/api/state`);
  if (!res.ok) {
    throw new Error(`Failed to fetch state: ${res.statusText}`);
  }
  return res.json();
}
async function sendLegitimateUpdate(version = "2.0.0") {
  const res = await fetch(`${API_BASE}/api/action?cmd=update&version=${encodeURIComponent(version)}`);
  return res.json();
}
async function simulateAttack(type) {
  const res = await fetch(`${API_BASE}/api/action?cmd=${type}`);
  return res.json();
}
async function resetSystem() {
  const res = await fetch(`${API_BASE}/api/action?cmd=reset`);
  return res.json();
}
async function runBenchmarks() {
  const res = await fetch(`${API_BASE}/api/action?cmd=benchmark`);
  return res.json();
}

// frontend/src/app.ts
class AppController {
  currentTab = "pipeline";
  currentTheme = "dark";
  pollInterval = null;
  logFilter = "all";
  lastLogCache = [];
  constructor() {
    this.initTheme();
    this.initEventListeners();
    this.startPolling();
  }
  initTheme() {
    const saved = localStorage.getItem("ev_wallbox_theme");
    this.currentTheme = saved || "dark";
    this.applyTheme(this.currentTheme);
  }
  toggleTheme() {
    this.currentTheme = this.currentTheme === "dark" ? "light" : "dark";
    localStorage.setItem("ev_wallbox_theme", this.currentTheme);
    this.applyTheme(this.currentTheme);
  }
  applyTheme(theme) {
    document.documentElement.setAttribute("data-theme", theme);
    const themeBtnText = document.getElementById("theme-toggle-text");
    const themeIcon = document.getElementById("theme-toggle-icon");
    if (themeBtnText) {
      themeBtnText.innerText = theme === "dark" ? "Light Mode" : "Dark Mode";
    }
    if (themeIcon) {
      themeIcon.innerHTML = theme === "dark" ? `<svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="5"/><line x1="12" y1="1" x2="12" y2="3"/><line x1="12" y1="21" x2="12" y2="23"/><line x1="4.22" y1="4.22" x2="5.64" y2="5.64"/><line x1="18.36" y1="18.36" x2="19.78" y2="19.78"/><line x1="1" y1="12" x2="3" y2="12"/><line x1="21" y1="12" x2="23" y2="12"/><line x1="4.22" y1="19.78" x2="5.64" y2="18.36"/><line x1="18.36" y1="5.64" x2="19.78" y2="4.22"/></svg>` : `<svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"/></svg>`;
    }
  }
  switchTab(tabId) {
    this.currentTab = tabId;
    document.querySelectorAll(".tab-pane").forEach((el) => el.classList.remove("active"));
    document.querySelectorAll(".nav-tab-btn").forEach((el) => {
      el.classList.remove("active");
      el.setAttribute("aria-selected", "false");
    });
    const targetPane = document.getElementById(`pane-${tabId}`);
    const targetBtn = document.getElementById(`tab-btn-${tabId}`);
    if (targetPane)
      targetPane.classList.add("active");
    if (targetBtn) {
      targetBtn.classList.add("active");
      targetBtn.setAttribute("aria-selected", "true");
      targetBtn.focus({ preventScroll: true });
    }
  }
  notify(message, type = "info") {
    const toast = document.getElementById("app-toast");
    const msgElem = document.getElementById("toast-msg");
    if (!toast || !msgElem)
      return;
    msgElem.innerText = message;
    toast.className = `toast-notice toast-${type} show`;
    setTimeout(() => {
      toast.classList.remove("show");
    }, 3500);
  }
  async syncTelemetry() {
    try {
      const state = await fetchState();
      const statusPill = document.getElementById("header-status-pill");
      const statusText = document.getElementById("header-status-text");
      if (statusText)
        statusText.innerText = state.status;
      if (statusPill) {
        statusPill.className = state.status === "ONLINE" ? "station-pill" : "station-pill rejected";
      }
      this.setText("kpi-device-id", state.device_id);
      this.setText("kpi-fw-version", `v${state.current_version}`);
      this.setText("kpi-seq-num", `#${state.last_sequence}`);
      this.setText("kpi-max-current", state.max_current);
      this.setText("pipeline-server-meta", `Firmware v${state.current_version} · Seq #${state.last_sequence}`);
      this.setText("pipeline-wallbox-meta", `Verify against ${state.device_id}`);
      this.setText("diag-device-id", state.device_id);
      this.setText("diag-fw-version", `v${state.current_version}`);
      this.setText("diag-seq-num", String(state.last_sequence));
      this.setText("diag-max-current", state.max_current);
      this.setText("diag-key-preview", state.key_preview);
      this.setText("diag-last-mac", state.last_hmac || "None (Awaiting update package)");
      const pkgPre = document.getElementById("inspect-package-json");
      if (pkgPre && state.last_package) {
        pkgPre.innerText = JSON.stringify(state.last_package, null, 2);
      }
      if (state.log && JSON.stringify(state.log) !== JSON.stringify(this.lastLogCache)) {
        this.lastLogCache = state.log;
        this.renderLogs(state.log);
      }
    } catch (err) {
      console.error("Telemetry sync error:", err);
    }
  }
  setText(elemId, value) {
    const el = document.getElementById(elemId);
    if (el)
      el.innerText = value;
  }
  setLogFilter(filter) {
    this.logFilter = filter;
    document.querySelectorAll(".log-filter-btn").forEach((btn) => {
      btn.classList.toggle("active", btn.getAttribute("data-filter") === filter);
    });
    this.renderLogs(this.lastLogCache);
  }
  renderLogs(logs) {
    const filtered = logs.filter((line) => {
      if (this.logFilter === "all")
        return true;
      if (this.logFilter === "ok") {
        return line.includes("✓") || line.includes("approved") || line.includes("complete") || line.includes("authenticated");
      }
      if (this.logFilter === "err") {
        return line.includes("❌") || line.includes("ALERT") || line.includes("rejected") || line.includes("FAILED");
      }
      if (this.logFilter === "warn") {
        return line.includes("⚠") || line.includes("REPLAY") || line.includes("MISMATCH");
      }
      return true;
    });
    const markup = filtered.map((raw) => {
      let cls = "log-info";
      let badge = "INFO";
      if (raw.includes("✓") || raw.includes("approved") || raw.includes("complete") || raw.includes("authenticated")) {
        cls = "log-ok";
        badge = "VALID";
      } else if (raw.includes("❌") || raw.includes("ALERT") || raw.includes("rejected") || raw.includes("FAILED")) {
        cls = "log-err";
        badge = "ALERT";
      } else if (raw.includes("⚠") || raw.includes("REPLAY") || raw.includes("MISMATCH")) {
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
    }).join("");

    document.querySelectorAll(".audit-terminal").forEach((terminal) => {
      terminal.innerHTML = markup;
      terminal.scrollTop = terminal.scrollHeight;
    });
  }
  escape(str) {
    return str.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
  }
  async runUpdate(version = null) {
    try {
      const versionInput = document.getElementById("update-version");
      const selectedVersion = version || (versionInput && versionInput.value.trim()) || "2.0.0";
      const res = await sendLegitimateUpdate(selectedVersion);
      if (res.success) {
        this.updatePipelineVerdict(true, `Installed v${selectedVersion}`, "Verified Authentic ✓");
      } else {
        this.updatePipelineVerdict(false, "Update Rejected", res.error_code || "Integrity Violation ✗");
      }
      this.notify(res.message || "Firmware updated successfully", "success");
      await this.syncTelemetry();
    } catch (err) {
      this.notify(`Update error: ${err}`, "error");
    }
  }
  async runAttack(type) {
    try {
      const res = await simulateAttack(type);
      this.updatePipelineVerdict(
        res.success,
        res.success ? "Attack Passed" : "Attack Blocked",
        res.error_code || "Security control active ✓"
      );
      this.notify(
        res.message || (res.success ? "Attack was not blocked" : "Attack blocked by wallbox"),
        res.success ? "error" : "info"
      );
      await this.syncTelemetry();
    } catch (err) {
      this.notify(`Simulation error: ${err}`, "error");
    }
  }
  async runReset() {
    try {
      const res = await resetSystem();
      this.updatePipelineVerdict(true, "Station Reset", "Baseline v1.0.0");
      this.notify(res.message || "State reset", "info");
      await this.syncTelemetry();
    } catch (err) {
      this.notify(`Reset error: ${err}`, "error");
    }
  }
  updatePipelineVerdict(success, title, meta) {
    const node = document.getElementById("node-verdict");
    const titleEl = document.getElementById("verdict-title");
    const metaEl = document.getElementById("verdict-meta");
    if (node) {
      node.className = success ? "conduit-node success-stage" : "conduit-node danger-stage";
    }
    if (titleEl)
      titleEl.innerText = title;
    if (metaEl) {
      metaEl.innerText = meta;
      metaEl.style.color = success ? "var(--emerald)" : "var(--rose)";
    }
  }
  async handleBenchmarks() {
    const loading = document.getElementById("bench-loading-state");
    if (loading)
      loading.style.display = "block";
    try {
      const res = await runBenchmarks();
      if (loading)
        loading.style.display = "none";
      if (res.benchmark) {
        this.renderBenchmarkTables(res.benchmark);
        this.notify("Empirical benchmarks completed successfully", "success");
      }
    } catch (err) {
      if (loading)
        loading.style.display = "none";
      this.notify(`Benchmark execution failure: ${err}`, "error");
    }
  }
  renderBenchmarkTables(b) {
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
      tblSizes.innerHTML = b.sizes.map((s) => `
        <tr>
          <td class="mono-num font-bold">${s.size_label}</td>
          <td class="mono-num">${s.standard_ms.toFixed(3)} ms</td>
          <td class="mono-num">${s.eea_experimental_ms.toFixed(3)} ms</td>
          <td class="mono-num font-bold text-emerald">${s.throughput_standard_mb_s.toFixed(1)} MB/s</td>
        </tr>
      `).join("");
    }
    const tblFleet = document.getElementById("tbl-bench-fleet");
    if (tblFleet) {
      tblFleet.innerHTML = b.fleet.map((f) => `
        <tr>
          <td class="mono-num font-bold">${f.device_count} units</td>
          <td class="mono-num">${f.server_signing_total_ms.toFixed(1)} ms</td>
          <td class="mono-num">${f.wallbox_verify_total_ms.toFixed(1)} ms</td>
          <td class="mono-num font-bold">${f.total_fleet_time_ms.toFixed(1)} ms</td>
          <td class="mono-num font-bold text-emerald">${f.success_rate_percent.toFixed(0)}% OK</td>
        </tr>
      `).join("");
    }
  }
  startPolling() {
    this.syncTelemetry();
    this.pollInterval = window.setInterval(() => this.syncTelemetry(), 2500);
  }
  initEventListeners() {
    window.app = this;
  }
}
window.addEventListener("DOMContentLoaded", () => {
  new AppController;
});
