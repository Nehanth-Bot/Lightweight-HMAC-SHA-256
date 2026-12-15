import { h } from "../vdom";
import { WallboxState } from "../types";

export interface StationViewProps {
  state: WallboxState;
  customVersion: string;
  onCustomVersionChange: (val: string) => void;
  onDeployUpdate: () => void;
}

export const StationView = ({
  state,
  customVersion,
  onCustomVersionChange,
  onDeployUpdate,
}: StationViewProps) => {
  return (
    <div className="tab-pane active" id="pane-station">
      <div className="split-workspace">
        {/* Hardware State Specification */}
        <div className="card-container">
          <div className="card-title-bar">
            <h3>
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <rect x="2" y="3" width="20" height="14" rx="2" ry="2"/>
                <line x1="8" y1="21" x2="16" y2="21"/>
                <line x1="12" y1="17" x2="12" y2="21"/>
              </svg>
              Charger Hardware Specification
            </h3>
            <span className="brand-badge">HARDWARE TELEMETRY</span>
          </div>

          <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: "16px", marginBottom: "24px" }}>
            <div className="kpi-tile" style={{ margin: 0 }}>
              <div className="kpi-info">
                <div className="kpi-label">Mains Voltage</div>
                <div className="kpi-val" style={{ color: "var(--accent-primary)" }}>
                  230.2 <span style={{ fontSize: "14px", fontWeight: 500 }}>V</span>
                </div>
                <div className="kpi-desc">50.0 Hz Single Phase AC</div>
              </div>
            </div>
            <div className="kpi-tile" style={{ margin: 0 }}>
              <div className="kpi-info">
                <div className="kpi-label">Controller Temp</div>
                <div className="kpi-val" style={{ color: "var(--emerald)" }}>
                  36.4 <span style={{ fontSize: "14px", fontWeight: 500 }}>&deg;C</span>
                </div>
                <div className="kpi-desc">Thermal Invariant: Normal</div>
              </div>
            </div>
          </div>

          <table className="data-table">
            <tbody>
              <tr>
                <td style={{ color: "var(--text-tertiary)", fontWeight: 700, width: "180px" }}>
                  Hardware Addressing
                </td>
                <td className="mono-num" style={{ color: "var(--accent-primary)" }}>
                  {state.device_id}
                </td>
              </tr>
              <tr>
                <td style={{ color: "var(--text-tertiary)", fontWeight: 700 }}>Installed Firmware</td>
                <td className="mono-num" style={{ color: "var(--emerald)" }}>
                  v{state.current_version}
                </td>
              </tr>
              <tr>
                <td style={{ color: "var(--text-tertiary)", fontWeight: 700 }}>Sequence Counter</td>
                <td className="mono-num">#{state.last_sequence}</td>
              </tr>
              <tr>
                <td style={{ color: "var(--text-tertiary)", fontWeight: 700 }}>Charging Current Limit</td>
                <td className="mono-num" style={{ color: "var(--emerald)" }}>
                  {state.max_current}
                </td>
              </tr>
              <tr>
                <td style={{ color: "var(--text-tertiary)", fontWeight: 700 }}>Secret Key Preview</td>
                <td className="mono-num" style={{ color: "var(--amber)" }}>
                  {state.key_preview}
                </td>
              </tr>
              <tr>
                <td style={{ color: "var(--text-tertiary)", fontWeight: 700 }}>Last Active HMAC</td>
                <td
                  className="mono-num"
                  style={{
                    fontSize: "11px",
                    wordBreak: "break-all",
                    color: "var(--accent-primary)",
                  }}
                >
                  {state.last_hmac || "None (Awaiting update package)"}
                </td>
              </tr>
            </tbody>
          </table>
        </div>

        {/* Manual Rollout & Defense Matrix */}
        <div className="card-container">
          <div className="card-title-bar">
            <h3>
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <path d="M21.21 15.89A10 10 0 1 1 8 2.83"/>
                <path d="M22 12A10 10 0 0 0 12 2v10z"/>
              </svg>
              OTA Package Dispatcher
            </h3>
            <span className="brand-badge">MANUAL RELEASE</span>
          </div>

          <p style={{ fontSize: "13px", color: "var(--text-secondary)", marginBottom: "16px" }}>
            Publish custom firmware images with signed canonical descriptors across the fleet.
          </p>

          <label
            style={{
              fontSize: "11px",
              fontWeight: 700,
              color: "var(--text-tertiary)",
              textTransform: "uppercase",
              marginBottom: "6px",
              display: "block",
            }}
          >
            TARGET FIRMWARE VERSION STRING
          </label>
          <div style={{ display: "flex", gap: "10px", marginBottom: "24px" }}>
            <input
              type="text"
              className="text-input"
              value={customVersion}
              onInput={(e: any) => onCustomVersionChange(e.target.value)}
            />
            <button className="btn-primary btn-emerald" onClick={onDeployUpdate}>
              Deploy
            </button>
          </div>

          <div className="card-title-bar" style={{ marginTop: "12px" }}>
            <h3>
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/>
              </svg>
              Enforced Security Guarantees
            </h3>
          </div>
          <ul style={{ fontSize: "12px", color: "var(--text-secondary)", lineHeight: 2, marginLeft: "20px" }}>
            <li>
              <strong>Constant-Time Tag Comparison:</strong> Eliminates timing side-channel leakage using <code>hmac.compare_digest</code>.
            </li>
            <li>
              <strong>Strict Sequence Monotonicity:</strong> Rejects packages where incoming sequence &le; last accepted sequence.
            </li>
            <li>
              <strong>Atomic Firmware Installation:</strong> State transitions occur only after all checks pass successfully.
            </li>
          </ul>
        </div>
      </div>
    </div>
  );
};
