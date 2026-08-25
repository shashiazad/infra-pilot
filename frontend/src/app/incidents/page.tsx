import { CreateIncidentButton } from "@/components/create-incident-button";
import { IncidentTable, MetricCard } from "@/components/operations-ui";
import { apiGet } from "@/lib/api";
import type { Incident } from "@/types";

export default async function IncidentsPage() {
  let incidents: Incident[] = [];
  let unavailable = false;

  try {
    incidents = await apiGet<Incident[]>("/incidents");
  } catch {
    unavailable = true;
  }

  const active = incidents.filter((incident) => incident.status !== "RESOLVED");

  return (
    <main className="page">
      <div className="page-header">
        <div>
          <span className="eyebrow">Incident queue</span>
          <h1>Incidents</h1>
          <p>Track, investigate, and resolve infrastructure degradation.</p>
        </div>
        <div className="header-actions">
          <CreateIncidentButton />
        </div>
      </div>
      {!unavailable && (
        <div className="metrics-grid">
          <MetricCard label="Total incidents" value={incidents.length} />
          <MetricCard
            label="Active"
            value={active.length}
            tone={active.length ? "yellow" : "green"}
          />
          <MetricCard
            label="SEV-1 active"
            value={active.filter((incident) => incident.severity === "SEV-1").length}
            tone="red"
          />
          <MetricCard
            label="Services affected"
            value={new Set(active.map((incident) => incident.service)).size}
          />
        </div>
      )}
      {unavailable ? (
        <div className="empty-state">
          <strong>Backend connection unavailable</strong>
          <p>Start the InfraPilot stack, then refresh this page.</p>
          <div className="technical-note">GET /api/v1/incidents</div>
        </div>
      ) : incidents.length === 0 ? (
        <div className="empty-state">
          <strong>No incidents</strong>
          <p>New infrastructure incidents will appear here.</p>
        </div>
      ) : (
        <section className="panel">
          <div className="panel-header">
            <h2>Incident records</h2>
            <span className="panel-subtitle">{incidents.length} records</span>
          </div>
          <IncidentTable incidents={incidents} />
        </section>
      )}
    </main>
  );
}
