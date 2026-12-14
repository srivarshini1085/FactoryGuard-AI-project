import React, { useEffect, useState } from "react";
import { getAlerts, getDashboard, getMachines, getRecommendations } from "./api.js";

const number = (value) => new Intl.NumberFormat("en-US").format(value ?? 0);

function Metric({ label, value, note, tone }) {
  return (
    <article className="metric-card">
      <div className="metric-top">
        <span>{label}</span>
        <span className={`metric-dot ${tone || ""}`} />
      </div>
      <strong>{value}</strong>
      <small>{note}</small>
    </article>
  );
}

function App() {
  const [data, setData] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    let active = true;
    Promise.all([getDashboard(), getMachines(), getAlerts(), getRecommendations()])
      .then(([dashboard, machines, alerts, recommendations]) => {
        if (active) setData({ dashboard, machines, alerts, recommendations });
      })
      .catch((cause) => {
        if (active) setError(cause.message);
      });
    return () => {
      active = false;
    };
  }, []);

  if (error) {
    return (
      <main className="page-shell">
        <Header state="error" />
        <section className="error-panel">
          <span className="eyebrow">BACKEND CONNECTION</span>
          <h1>Plant data is unavailable</h1>
          <p>{error}</p>
          <p>Start the FastAPI service on port 8000, then refresh this page.</p>
        </section>
      </main>
    );
  }

  if (!data) {
    return (
      <main className="page-shell">
        <Header state="connecting" />
        <div className="loading">Connecting to plant services<span>...</span></div>
      </main>
    );
  }

  const { dashboard, machines, alerts, recommendations } = data;
  return (
    <main className="page-shell">
      <Header state="connected" />
      <section className="hero">
        <div>
          <span className="eyebrow">OPERATIONS INTELLIGENCE / PLANT 01</span>
          <h1>Production, <span>before disruption.</span></h1>
          <p>Operational signals and transparent risk prioritization for your plant.</p>
        </div>
        <div className={`status-pill ${dashboard.plant_status === "AT RISK" ? "risk" : ""}`}>
          <span />{dashboard.plant_status}
        </div>
      </section>

      <section className="metric-grid" aria-label="Plant summary">
        <Metric label="Production lines" value={number(dashboard.production_lines)} note="Across the plant" />
        <Metric label="Active alerts" value={number(dashboard.active_alerts)} note="High and critical" tone="orange" />
        <Metric label="High-risk machines" value={number(dashboard.high_risk_machines)} note="Requires review" tone="red" />
        <Metric label="Units at risk" value={number(dashboard.units_at_risk)} note="Illustrative planning estimate" tone="blue" />
      </section>

      <section className="content-grid">
        <article className="panel machine-panel">
          <div className="panel-heading">
            <div><span className="eyebrow">LIVE MONITORING</span><h2>Machine overview</h2></div>
            <span className="count-label">{machines.length} machines</span>
          </div>
          <div className="table-scroll">
            <table>
              <thead><tr><th>Machine</th><th>Line</th><th>Risk</th><th>Score</th><th>Top signal</th></tr></thead>
              <tbody>
                {machines.map((machine) => (
                  <tr key={machine.machine_id}>
                    <td className="machine-id">{machine.machine_id}</td>
                    <td>{machine.line_id}</td>
                    <td><span className={`risk-label ${machine.risk_level.toLowerCase()}`}>{machine.risk_level}</span></td>
                    <td><div className="score-cell"><div className="score-track"><i style={{ width: `${machine.risk_score}%` }} /></div><b>{machine.risk_score}</b></div></td>
                    <td>{machine.top_factors[0] || "No elevated signals"}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </article>

        <aside className="panel alerts-panel">
          <div className="panel-heading">
            <div><span className="eyebrow">PRIORITIZED BY BUSINESS IMPACT</span><h2>Risk alerts</h2></div>
            <span className="alert-count">{alerts.length}</span>
          </div>
          <div className="alert-list">
            {alerts.length === 0 && <p className="empty-state">No high or critical alerts.</p>}
            {alerts.map((alert) => (
              <article className="alert-item" key={alert.machine_id}>
                <div className="alert-mark" />
                <div className="alert-body">
                  <div className="alert-title"><strong>{alert.machine_id}</strong><span>{alert.risk_level}</span></div>
                  <p>{alert.explanation}</p>
                  <small>{number(alert.business_impact.units_at_risk)} illustrative units at risk</small>
                </div>
              </article>
            ))}
          </div>
        </aside>
      </section>

      <section className="panel recommendations">
        <div className="panel-heading">
          <div><span className="eyebrow">NEXT BEST ACTIONS</span><h2>Recommended response</h2></div>
          <span className="count-label">Rule-based suggestions</span>
        </div>
        <div className="recommendation-grid">
          {recommendations.map((item) => (
            <article className="recommendation-item" key={item.machine_id}>
              <span className="recommendation-machine">{item.machine_id} <i>{item.line_id}</i></span>
              {item.recommended_actions.map((action) => <p key={action}>{action}</p>)}
            </article>
          ))}
          {recommendations.length === 0 && <p className="empty-state">No actions require prioritization.</p>}
        </div>
      </section>
      <footer>FactoryGuard AI <span>·</span> Demo data and transparent rules; not a validated ML model.</footer>
    </main>
  );
}

function Header({ state }) {
  const statusText = state === "connected"
    ? "API connected"
    : state === "error"
      ? "API unavailable"
      : "Connecting to API";
  return (
    <header className="topbar">
      <a className="brand" href="/" aria-label="FactoryGuard AI home"><span className="brand-mark">F</span>FactoryGuard<span className="brand-light">AI</span></a>
      <div className="topbar-right"><span className={`connection-dot ${state}`} />{statusText} <span className="divider">/</span> DEMO ENVIRONMENT</div>
    </header>
  );
}

export default App;

