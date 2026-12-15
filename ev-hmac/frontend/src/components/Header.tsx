import { h } from "../vdom";
import { ShieldIcon, RefreshIcon, PlayIcon } from "./Icons";
import { WallboxStatus } from "../types";

export interface HeaderProps {
  status: WallboxStatus;
  theme: "dark" | "light";
  onToggleTheme: () => void;
  onReset: () => void;
  onStartTour: () => void;
}

export const Header = ({
  status,
  theme,
  onToggleTheme,
  onReset,
  onStartTour,
}: HeaderProps) => (
  <header className="app-header">
    <div className="header-container">
      {/* Brand & System Mode */}
      <div className="brand-section">
        <div className="brand-shield">
          <ShieldIcon size={20} />
        </div>
        <div className="brand-text">
          <div className="brand-title">
            EV-WALLBOX SECURE-OTA
            <span className="brand-badge">ENTERPRISE v2.6</span>
          </div>
          <div className="brand-sub">HMAC-SHA-256 &bull; EXTENDED EUCLIDEAN &bull; REPLAY DEFENSE</div>
        </div>
      </div>

      {/* Quick Action Clusters */}
      <div className="header-telemetry">
        {/* Live Status Pill */}
        <div
          id="header-status-pill"
          className={`station-pill ${status === "ONLINE" ? "" : "rejected"}`}
        >
          <div className="pulse-indicator"></div>
          <span id="header-status-text">{status}</span>
        </div>

        {/* Guided Tour Trigger (Viva Mode) */}
        <button
          className="btn-primary btn-emerald"
          style={{ padding: "6px 12px", fontSize: "12px", gap: "6px" }}
          onClick={onStartTour}
          title="Launch 60-Second Guided Viva Demonstration"
        >
          <PlayIcon size={12} />
          <span>Walkthrough Mode</span>
        </button>

        {/* Theme Toggle */}
        <button
          className="btn-icon-subtle"
          onClick={onToggleTheme}
          title="Toggle Light / Dark Theme"
        >
          <span>{theme === "dark" ? "☀️ Light" : "🌙 Dark"}</span>
        </button>

        {/* Reset State */}
        <button
          className="btn-icon-subtle"
          onClick={onReset}
          title="Reset Simulation to Initial Baseline"
        >
          <RefreshIcon size={13} />
          <span>Reset</span>
        </button>
      </div>
    </div>
  </header>
);
