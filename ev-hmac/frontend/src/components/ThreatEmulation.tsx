import { h } from "../vdom";
import { ThreatScenario } from "../types";
import { CheckIcon } from "./Icons";

export interface ThreatEmulationProps {
  onExecuteAttack: (type: "tamper" | "replay" | "wrong_key" | "wrong_device") => void;
}

export const ThreatEmulation = ({ onExecuteAttack }: ThreatEmulationProps) => {
  const scenarios: ThreatScenario[] = [
    {
      id: "tamper",
      title: "Firmware Tampering Attack",
      cwe: "CWE-353: Missing Integrity Check",
      mitre: "T1055 &bull; Process Injection",
      description:
        "Attacker intercepts firmware update in transit and modifies binary instructions to override charging limits from 16A to 64A, keeping the publisher's original HMAC tag.",
      payloadDiff:
        "- PARAMETER: MAX_CURRENT=16A\n+ INJECTED: MAX_CHARGING_CURRENT=64A (OVERHEAT RISK)",
      defenseVerification:
        "HMAC Recalculation Checksum Mismatch: Wallbox recalculates tag over modified bitstream; tags differ bit-for-bit.",
    },
    {
      id: "replay",
      title: "Replay / Downgrade Attack",
      cwe: "CWE-294: Authentication Bypass by Capture-replay",
      mitre: "T1556 &bull; Modify Authentication Process",
      description:
        "Attacker captures authentic past update #14 with valid cryptographic HMAC and replays it to rollback charger firmware or disrupt charging schedules.",
      payloadDiff:
        "Incoming Sequence: 14\nStation Last Accepted Sequence: 14\nCondition Evaluated: 14 > 14 (FALSE)",
      defenseVerification:
        "Monotonic Sequence Verification: Wallbox enforces strictly increasing counter invariant (Sin > Slast). Replays rejected instantly.",
    },
    {
      id: "wrong_key",
      title: "Unauthorized Key Forgery",
      cwe: "CWE-347: Improper Verification of Cryptographic Signature",
      mitre: "T1588.004 &bull; Digital Certificates",
      description:
        "Attacker crafts unauthorized binary payload and signs it using their own randomly generated 256-bit secret key, attempting to spoof the cloud publisher.",
      payloadDiff:
        "Attacker Key: e4c291...38a1 (Random 256-bit)\nWallbox Provisioned Key: Pre-shared factory secret in secure storage",
      defenseVerification:
        "Pre-Shared Key Invariance: Constant-time comparison using hmac.compare_digest prevents forgery and timing leaks.",
    },
    {
      id: "wrong_device",
      title: "Device Addressing Misdirection",
      cwe: "CWE-284: Improper Access Control",
      mitre: "T1566 &bull; Phishing / Delivery",
      description:
        "A valid update intended for EV-WALLBOX-999 is misdelivered or re-routed to this station. Addressing isolation rejects mismatched payloads.",
      payloadDiff:
        "Package Target Device: EV-WALLBOX-999\nLocal Station Hardware ID: EV-WALLBOX-001\nMatch: FALSE",
      defenseVerification:
        "Signed Canonical Addressing: Device ID is included in signed manifest fields. Mismatch triggers immediate drop.",
    },
  ];

  return (
    <div className="tab-pane active" id="pane-attacks">
      <div className="panel-header-row" style={{ marginBottom: "24px" }}>
        <div className="panel-title-group">
          <h2>
            <svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"/>
              <line x1="12" y1="9" x2="12" y2="13"/>
              <line x1="12" y1="17" x2="12.01" y2="17"/>
            </svg>
            Threat Emulation Matrix
          </h2>
          <p>Active penetration testing suite simulating four network attack vectors against the charging station.</p>
        </div>
        <div
          className="brand-badge"
          style={{
            background: "var(--rose-dim)",
            color: "var(--rose)",
            borderColor: "var(--rose-border)",
          }}
        >
          RED TEAM SUITE
        </div>
      </div>

      <div className="threat-matrix-grid">
        {scenarios.map((s) => (
          <div key={s.id} className="threat-card">
            <div className="threat-top">
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                <span className="threat-badge">{s.cwe.split(":")[0]}</span>
                <span style={{ fontSize: "10px", color: "var(--text-tertiary)", fontFamily: "var(--font-mono)" }}>
                  {s.mitre.split("&bull;")[0]}
                </span>
              </div>
              <div className="threat-name">{s.title}</div>
              <div className="threat-desc">{s.description}</div>

              {/* Exploit Diff snippet */}
              <div style={{ marginTop: "6px" }}>
                <span style={{ fontSize: "10px", fontWeight: 700, color: "var(--text-tertiary)", textTransform: "uppercase" }}>
                  Exploit Payload Diff:
                </span>
                <pre
                  style={{
                    background: "var(--bg-inset)",
                    border: "1px solid var(--border-light)",
                    borderRadius: "var(--radius-sm)",
                    padding: "8px",
                    fontSize: "11px",
                    fontFamily: "var(--font-mono)",
                    color: "var(--rose)",
                    marginTop: "4px",
                    whiteSpace: "pre-wrap",
                  }}
                >
                  {s.payloadDiff}
                </pre>
              </div>
            </div>

            <div>
              <button
                className="btn-primary btn-rose"
                style={{ width: "100%", marginBottom: "10px" }}
                onClick={() => onExecuteAttack(s.id)}
              >
                Execute Exploit Test
              </button>
              <div className="threat-verdict-box">
                <CheckIcon size={14} />
                <span>{s.defenseVerification}</span>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};
