"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";

const nav = [
  ["/overview", "OV", "Overview"],
  ["/incidents", "IN", "Incidents"],
  ["/investigations", "IX", "Investigations"],
  ["/services", "SV", "Services"],
  ["/runbooks", "RB", "Runbooks"],
  ["/remediations", "RM", "Remediations"],
] as const;

function pageTitle(path: string) {
  if (path.startsWith("/investigations/")) return "Investigation detail";
  if (path.startsWith("/incidents/")) return "Incident detail";
  return nav.find(([href]) => path.startsWith(href))?.[2] ?? "Operations";
}

export function AppShell({ children }: { children: React.ReactNode }) {
  const path = usePathname();

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <Link href="/overview" className="brand">
          <span className="brand-mark">IP</span>
          <span>
            <strong>InfraPilot</strong>
            <small>Incident operations</small>
          </span>
        </Link>
        <span className="nav-label">Workspace</span>
        <nav className="nav-list" aria-label="Primary navigation">
          {nav.map(([href, icon, label]) => (
            <Link
              key={href}
              href={href}
              className={`nav-item ${
                path === href || path.startsWith(`${href}/`)
                  ? "nav-item-active"
                  : ""
              }`}
            >
              <span className="nav-icon">{icon}</span>
              {label}
            </Link>
          ))}
        </nav>
        <div className="sidebar-foot">
          <strong>Local demo</strong>
          <div className="system-line">
            <span className="status-dot" /> Kubernetes target configured
          </div>
          <div className="system-line">
            <span className="status-dot" /> Prometheus target configured
          </div>
          <div className="system-line">
            <span className="status-dot" /> Read-only MCP investigation
          </div>
          <Link href="/settings" className="settings-link">
            Settings
          </Link>
        </div>
      </aside>
      <div className="main-column">
        <header className="topbar">
          <span className="topbar-title">{pageTitle(path)}</span>
          <select className="selector" aria-label="Environment">
            <option>Prod demo</option>
          </select>
          <select className="selector" aria-label="Namespace">
            <option>prod-demo</option>
          </select>
          <span className="cluster-health">Live status is shown in Services</span>
          <span className="avatar" title="Local operator">
            SO
          </span>
        </header>
        {children}
      </div>
    </div>
  );
}
