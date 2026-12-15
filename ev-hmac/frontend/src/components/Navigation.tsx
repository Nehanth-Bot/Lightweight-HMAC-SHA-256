import { h } from "../vdom";
import {
  PipelineIcon,
  CryptoIcon,
  StationIcon,
  ThreatIcon,
  BenchmarkIcon,
  LogsIcon,
} from "./Icons";
import { NavTabId } from "../types";

export interface NavigationProps {
  currentTab: NavTabId;
  onSelectTab: (tab: NavTabId) => void;
  unresolvedThreatCount?: number;
}

export const Navigation = ({
  currentTab,
  onSelectTab,
}: NavigationProps) => {
  const tabs: { id: NavTabId; label: string; roleTag: string; icon: any }[] = [
    {
      id: "pipeline",
      label: "Overview & Pipeline",
      roleTag: "ALL ROLES",
      icon: <PipelineIcon size={15} />,
    },
    {
      id: "crypto",
      label: "EEA Math",
      roleTag: "SHA-256 / EEA",
      icon: <CryptoIcon size={15} />,
    },
    {
      id: "station",
      label: "Wallbox Station",
      roleTag: "HARDWARE SIM",
      icon: <StationIcon size={15} />,
    },
    {
      id: "attacks",
      label: "Threat Engine",
      roleTag: "RED TEAM",
      icon: <ThreatIcon size={15} />,
    },
    {
      id: "benchmarks",
      label: "Benchmarks",
      roleTag: "PERFORMANCE",
      icon: <BenchmarkIcon size={15} />,
    },
    {
      id: "logs",
      label: "Live Hardware Logs",
      roleTag: "AUDIT STREAM",
      icon: <LogsIcon size={15} />,
    },
  ];

  return (
    <nav className="nav-tab-list" style={{ marginBottom: "20px" }}>
      {tabs.map((tab) => {
        const isActive = currentTab === tab.id;
        return (
          <button
            key={tab.id}
            id={`tab-btn-${tab.id}`}
            className={`nav-tab-btn ${isActive ? "active" : ""}`}
            onClick={() => onSelectTab(tab.id)}
          >
            {tab.icon}
            <span>{tab.label}</span>
            <span
              style={{
                fontSize: "9px",
                opacity: isActive ? 0.9 : 0.6,
                padding: "1px 5px",
                borderRadius: "3px",
                background: isActive ? "rgba(0,0,0,0.2)" : "rgba(255,255,255,0.06)",
                fontFamily: "var(--font-mono)",
                marginLeft: "2px",
              }}
            >
              {tab.roleTag}
            </span>
          </button>
        );
      })}
    </nav>
  );
};
