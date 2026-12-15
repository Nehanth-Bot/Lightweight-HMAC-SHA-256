import { h } from "../vdom";
import { BenchmarkSuiteResult } from "../types";

export interface BenchmarkDashboardProps {
  benchmarks: BenchmarkSuiteResult | null;
  isLoading: boolean;
  onRunBenchmarks: () => void;
}

export const BenchmarkDashboard = ({
  benchmarks,
  isLoading,
  onRunBenchmarks,
}: BenchmarkDashboardProps) => {
  return (
    <div className="tab-pane active" id="pane-benchmarks">
      <div className="card-container" style={{ marginBottom: "24px" }}>
        <div className="card-title-bar">
          <div>
            <h3>
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <line x1="18" y1="20" x2="18" y2="10"/>
                <line x1="12" y1="20" x2="12" y2="4"/>
                <line x1="6" y1="20" x2="6" y2="14"/>
              </svg>
              Empirical Performance Benchmark Suite
            </h3>
            <p style={{ fontSize: "13px", color: "var(--text-secondary)", marginTop: "4px" }}>
              Empirical latency and throughput benchmarking across 1,000 iterations measured with <code>time.perf_counter()</code>.
            </p>
          </div>
          <button
            className="btn-primary btn-cyan"
            onClick={onRunBenchmarks}
            disabled={isLoading}
          >
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <polygon points="5 3 19 12 5 21 5 3"/>
            </svg>
            <span>{isLoading ? "Running Tests..." : "Run Empirical Benchmarks"}</span>
          </button>
        </div>

        {isLoading && (
          <div
            style={{
              padding: "24px",
              textAlign: "center",
              color: "var(--accent-primary)",
              fontFamily: "var(--font-mono)",
            }}
          >
            Executing 1,000 empirical timing iterations across cryptographic implementations...
          </div>
        )}

        {benchmarks && (
          <div id="bench-results-deck">
            {/* Test 1 & 2: Methods & Latency */}
            <div className="split-workspace" style={{ marginBottom: "24px" }}>
              <div>
                <h4 style={{ fontSize: "13px", fontWeight: 700, color: "var(--accent-primary)", marginBottom: "8px" }}>
                  HMAC Methods Comparison (1,000 runs, 1 KB image)
                </h4>
                <table className="data-table">
                  <thead>
                    <tr>
                      <th>Implementation</th>
                      <th>Latency</th>
                      <th>Relative Scale</th>
                    </tr>
                  </thead>
                  <tbody>
                    <tr>
                      <td><strong>Standard HMAC-SHA-256</strong> (Native C)</td>
                      <td className="mono-num">{benchmarks.methods.standard_us_per_op.toFixed(2)} µs</td>
                      <td><div className="latency-meter"><div className="meter-fill" style={{ width: "35%" }} /></div></td>
                    </tr>
                    <tr>
                      <td><strong>Educational HMAC</strong> (Pure Python RFC 2104)</td>
                      <td className="mono-num">{benchmarks.methods.educational_us_per_op.toFixed(2)} µs</td>
                      <td><div className="latency-meter"><div className="meter-fill" style={{ width: "100%" }} /></div></td>
                    </tr>
                    <tr>
                      <td><strong>Precomputed State HMAC</strong></td>
                      <td className="mono-num">{benchmarks.methods.precomputed_us_per_op.toFixed(2)} µs</td>
                      <td><div className="latency-meter"><div className="meter-fill" style={{ width: "17%" }} /></div></td>
                    </tr>
                    <tr>
                      <td><strong>EEA Precomputation Layer</strong></td>
                      <td className="mono-num">{benchmarks.methods.eea_us_per_op.toFixed(2)} µs</td>
                      <td><div className="latency-meter"><div className="meter-fill" style={{ width: "38%" }} /></div></td>
                    </tr>
                  </tbody>
                </table>
              </div>

              <div>
                <h4 style={{ fontSize: "13px", fontWeight: 700, color: "var(--accent-primary)", marginBottom: "8px" }}>
                  Tag Generation vs. Verification Latency
                </h4>
                <table className="data-table">
                  <thead>
                    <tr>
                      <th>Operation</th>
                      <th>Latency</th>
                      <th>Relative Scale</th>
                    </tr>
                  </thead>
                  <tbody>
                    <tr>
                      <td><strong>HMAC Generation</strong></td>
                      <td className="mono-num">{benchmarks.gen_ver.generation_us_per_op.toFixed(2)} µs</td>
                      <td><div className="latency-meter"><div className="meter-fill" style={{ width: "90%" }} /></div></td>
                    </tr>
                    <tr>
                      <td><strong>HMAC Verification</strong> (compare_digest)</td>
                      <td className="mono-num">{benchmarks.gen_ver.verification_us_per_op.toFixed(2)} µs</td>
                      <td><div className="latency-meter"><div className="meter-fill" style={{ width: "100%" }} /></div></td>
                    </tr>
                  </tbody>
                </table>
              </div>
            </div>

            {/* Test 3 & 4: Payload Sizes & Fleet Scaling */}
            <div className="split-workspace">
              <div>
                <h4 style={{ fontSize: "13px", fontWeight: 700, color: "var(--accent-primary)", marginBottom: "8px" }}>
                  Payload Size Throughput Scaling (1 KB to 5 MB)
                </h4>
                <table className="data-table">
                  <thead>
                    <tr>
                      <th>Image Size</th>
                      <th>Standard</th>
                      <th>EEA Layer</th>
                      <th>Throughput</th>
                    </tr>
                  </thead>
                  <tbody>
                    {benchmarks.sizes.map((s) => (
                      <tr key={s.size_bytes}>
                        <td className="mono-num font-bold">{s.size_label}</td>
                        <td className="mono-num">{s.standard_ms.toFixed(3)} ms</td>
                        <td className="mono-num">{s.eea_experimental_ms.toFixed(3)} ms</td>
                        <td className="mono-num font-bold text-emerald">
                          {s.throughput_standard_mb_s.toFixed(1)} MB/s
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>

              <div>
                <h4 style={{ fontSize: "13px", fontWeight: 700, color: "var(--accent-primary)", marginBottom: "8px" }}>
                  Fleet Broadcast Scaling (10 to 1,000 Stations)
                </h4>
                <table className="data-table">
                  <thead>
                    <tr>
                      <th>Fleet Size</th>
                      <th>Signing</th>
                      <th>Verify</th>
                      <th>Total Time</th>
                      <th>Success</th>
                    </tr>
                  </thead>
                  <tbody>
                    {benchmarks.fleet.map((f) => (
                      <tr key={f.device_count}>
                        <td className="mono-num font-bold">{f.device_count} units</td>
                        <td className="mono-num">{f.server_signing_total_ms.toFixed(1)} ms</td>
                        <td className="mono-num">{f.wallbox_verify_total_ms.toFixed(1)} ms</td>
                        <td className="mono-num font-bold">{f.total_fleet_time_ms.toFixed(1)} ms</td>
                        <td className="mono-num font-bold text-emerald">
                          {f.success_rate_percent.toFixed(0)}% OK
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};
