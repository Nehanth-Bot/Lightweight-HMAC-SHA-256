import { h } from "../vdom";
import { WallboxState } from "../types";
import { CheckIcon, CrossIcon } from "./Icons";

export interface PipelineFlowProps {
  state: WallboxState;
  verdictSuccess: boolean | null;
  verdictTitle: string;
  verdictMeta: string;
  onUpdate: (version?: string) => void;
  onAttack: (type: "tamper" | "replay" | "wrong_key" | "wrong_device") => void;
  onNavigateToTab: (tabId: any) => void;
}

export const PipelineFlow = ({
  state,
  verdictSuccess,
  verdictTitle,
  verdictMeta,
  onUpdate,
  onAttack,
}: PipelineFlowProps) => {
  const isVerdictApproved = verdictSuccess === true || verdictSuccess === null;

  return (
    <div className="tab-pane active" id="pane-pipeline">
      {/* 5-STAGE VISUAL CONDUIT */}
      <div className="pipeline-panel">
        <div className="panel-header-row">
          <div className="panel-title-group">
            <h2>
              <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2">
                <polyline points="22 12 18 12 15 21 9 3 6 12 2 12"/>
              </svg>
              Cryptographic OTA Authentication Pipeline
            </h2>
            <p>End-to-end trace from Server signing to Wallbox hardware verification.</p>
          </div>
          <div className="brand-badge">SECURE CONDUIT</div>
        </div>

        <div className="flow-conduit">
          {/* Node 1: Server */}
          <div className="conduit-node" id="node-server">
            <div className="node-header">
              <div className="node-icon-bubble">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <rect x="2" y="2" width="20" height="8" rx="2" ry="2"/>
                  <rect x="2" y="14" width="20" height="8" rx="2" ry="2"/>
                  <line x1="6" y1="6" x2="6.01" y2="6"/>
                  <line x1="6" y1="18" x2="6.01" y2="18"/>
                </svg>
              </div>
              <span className="node-step-tag">STAGE 01</span>
            </div>
            <div className="node-title">EV Company Server</div>
            <div className="node-meta">Firmware v2.0 (Seq #{state.last_sequence + 1})</div>
          </div>

          <div className="conduit-arrow">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <polyline points="9 18 15 12 9 6"/>
            </svg>
          </div>

          {/* Node 2: HMAC Engine */}
          <div className="conduit-node" id="node-hmac">
            <div className="node-header">
              <div className="node-icon-bubble">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <rect x="3" y="11" width="18" height="11" rx="2" ry="2"/>
                  <path d="M7 11V7a5 5 0 0 1 10 0v4"/>
                </svg>
              </div>
              <span className="node-step-tag">STAGE 02</span>
            </div>
            <div className="node-title">HMAC-SHA-256 Engine</div>
            <div className="node-meta">Key: {state.key_preview.slice(0, 10)}...</div>
          </div>

          <div className="conduit-arrow">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <polyline points="9 18 15 12 9 6"/>
            </svg>
          </div>

          {/* Node 3: OTA Transit */}
          <div className="conduit-node" id="node-transit">
            <div className="node-header">
              <div className="node-icon-bubble">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <circle cx="12" cy="12" r="2"/>
                  <path d="M16.24 7.76a6 6 0 0 1 0 8.49m-8.48-.01a6 6 0 0 1 0-8.49m11.31-2.82a10 10 0 0 1 0 14.14m-14.14 0a10 10 0 0 1 0-14.14"/>
                </svg>
              </div>
              <span className="node-step-tag">STAGE 03</span>
            </div>
            <div className="node-title">OTA Transport</div>
            <div className="node-meta">Signed Binary + Manifest</div>
          </div>

          <div className="conduit-arrow">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <polyline points="9 18 15 12 9 6"/>
            </svg>
          </div>

          {/* Node 4: Wallbox Charger */}
          <div className="conduit-node" id="node-wallbox">
            <div className="node-header">
              <div className="node-icon-bubble">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"/>
                </svg>
              </div>
              <span className="node-step-tag">STAGE 04</span>
            </div>
            <div className="node-title">EV Wallbox Charger</div>
            <div className="node-meta">Recalculate &amp; Compare</div>
          </div>

          <div className="conduit-arrow">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <polyline points="9 18 15 12 9 6"/>
            </svg>
          </div>

          {/* Node 5: Verdict */}
          <div
            className={`conduit-node ${
              isVerdictApproved ? "success-stage" : "danger-stage"
            }`}
            id="node-verdict"
          >
            <div className="node-header">
              <div
                className="node-icon-bubble"
                style={{
                  background: isVerdictApproved
                    ? "var(--emerald-dim)"
                    : "var(--rose-dim)",
                  color: isVerdictApproved ? "var(--emerald)" : "var(--rose)",
                }}
              >
                {isVerdictApproved ? <CheckIcon size={16} /> : <CrossIcon size={16} />}
              </div>
              <span
                className="node-step-tag"
                style={{
                  color: isVerdictApproved ? "var(--emerald)" : "var(--rose)",
                }}
              >
                VERDICT
              </span>
            </div>
            <div className="node-title" id="verdict-title">
              {verdictTitle || "Approved"}
            </div>
            <div
              className="node-meta"
              id="verdict-meta"
              style={{
                color: isVerdictApproved ? "var(--emerald)" : "var(--rose)",
                fontWeight: 700,
              }}
            >
              {verdictMeta || `Installed v${state.current_version}`}
            </div>
          </div>
        </div>

        {/* Action Controls Deck */}
        <div className="action-deck">
          <button
            className="btn-primary btn-emerald"
            onClick={() => onUpdate("2.0.0")}
            title="Deploy official v2.0 firmware image with authentic HMAC tag"
          >
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <polygon points="5 3 19 12 5 21 5 3"/>
            </svg>
            Send Authentic Update v2.0
          </button>

          <button
            className="btn-primary btn-rose"
            onClick={() => onAttack("tamper")}
            title="Simulate attacker altering firmware payload from 16A to 64A"
          >
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <circle cx="12" cy="12" r="10"/>
              <line x1="4.93" y1="4.93" x2="19.07" y2="19.07"/>
            </svg>
            Tamper Firmware Payload
          </button>

          <button
            className="btn-primary btn-amber"
            onClick={() => onAttack("replay")}
            title="Simulate replay attack with an outdated sequence number"
          >
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <polyline points="1 4 1 10 7 10"/>
              <path d="M3.51 15a9 9 0 1 0 2.13-9.36L1 10"/>
            </svg>
            Replay Old Sequence #14
          </button>

          <button
            className="btn-primary btn-ghost"
            onClick={() => onAttack("wrong_key")}
            title="Simulate forging signature using an unauthorized key"
          >
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <circle cx="7.5" cy="15.5" r="5.5"/>
              <path d="m21 2-9.6 9.6"/>
              <path d="m15.5 7.5 3 3L22 7l-3-3"/>
            </svg>
            Sign with Wrong Key
          </button>

          <button
            className="btn-primary btn-ghost"
            onClick={() => onAttack("wrong_device")}
            title="Simulate misdirected package intended for another charger"
          >
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <rect x="2" y="2" width="20" height="8" rx="2" ry="2"/>
              <line x1="6" y1="6" x2="6.01" y2="6"/>
            </svg>
            Address Misdirection
          </button>
        </div>
      </div>

      {/* DUAL WORKSPACE SPLIT */}
      <div className="split-workspace">
        {/* Canonical Package Manifest */}
        <div className="card-container">
          <div className="card-title-bar">
            <h3>
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <polyline points="16 18 22 12 16 6"/>
                <polyline points="8 6 2 12 8 18"/>
              </svg>
              Canonical Package Manifest
            </h3>
            <span className="brand-badge">RFC 2104 CANONICAL JSON</span>
          </div>
          <pre className="code-viewport" id="inspect-package-json">
            {state.last_package
              ? JSON.stringify(state.last_package, null, 2)
              : "Awaiting package dispatch..."}
          </pre>
        </div>

        {/* Live Hardware Telemetry Stream */}
        <div className="card-container">
          <div className="card-title-bar">
            <h3>
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <polyline points="4 17 10 11 4 5"/>
                <line x1="12" y1="19" x2="20" y2="19"/>
              </svg>
              Wallbox Audit &amp; Hardware Telemetry Stream
            </h3>
            <span
              className="brand-badge"
              style={{
                background: "var(--emerald-dim)",
                color: "var(--emerald)",
                borderColor: "var(--emerald-border)",
              }}
            >
              LIVE CONSOLE
            </span>
          </div>
          <div className="audit-terminal" id="audit-terminal-stream">
            {state.log.map((line, idx) => {
              let cls = "log-info";
              let badge = "INFO";
              if (
                line.includes("✓") ||
                line.includes("approved") ||
                line.includes("complete") ||
                line.includes("authenticated")
              ) {
                cls = "log-ok";
                badge = "VALID";
              } else if (
                line.includes("❌") ||
                line.includes("ALERT") ||
                line.includes("rejected") ||
                line.includes("FAILED")
              ) {
                cls = "log-err";
                badge = "ALERT";
              } else if (
                line.includes("⚠") ||
                line.includes("REPLAY") ||
                line.includes("MISMATCH")
              ) {
                cls = "log-warn";
                badge = "WARN";
              }

              return (
                <div key={idx} className={`log-entry ${cls}`}>
                  <span className={`log-badge ${cls}`}>{badge}</span>
                  <span className="log-text">{line}</span>
                </div>
              );
            })}
          </div>
        </div>
      </div>
    </div>
  );
};
