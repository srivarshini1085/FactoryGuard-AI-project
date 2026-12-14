import React, { useCallback, useEffect, useMemo, useState } from 'react';
import {
  Activity,
  AlertTriangle,
  BarChart3,
  Bot,
  Cpu,
  RefreshCw,
  ShieldAlert,
  Sparkles,
  Wifi,
  WifiOff,
} from 'lucide-react';
import {
  Bar,
  BarChart,
  CartesianGrid,
  Legend,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import {
  API_BASE_URL,
  USE_MOCK,
  fetchFactoryGuardSnapshot,
} from './services/api';
import {
  ProductionStatusBadge,
  RiskLevelBadge,
  SeverityBadge,
  getRiskBarColor,
  resolveRiskTone,
} from './components/StatusBadges';
import { EmptyState, LoadingBlock } from './components/SectionState';

function unwrapList(payload, candidateKeys = []) {
  if (Array.isArray(payload)) return payload;
  if (payload && typeof payload === 'object') {
    for (const key of ['items', 'data', 'results', ...candidateKeys]) {
      if (Array.isArray(payload[key])) return payload[key];
    }
  }
  return [];
}

function formatRiskScore(rawScore) {
  const numeric = Number(rawScore);
  if (Number.isNaN(numeric)) return 0;
  return numeric <= 1 ? Math.round(numeric * 100) : Math.round(numeric);
}

function buildLineComparison(dashboard, machines) {
  const fromDashboard = dashboard?.production_comparison;
  if (Array.isArray(fromDashboard) && fromDashboard.length > 0) {
    return fromDashboard;
  }

  if (!Array.isArray(machines) || machines.length === 0) {
    return [];
  }

  const grouped = new Map();
  for (const item of machines) {
    const lineName = item.line || 'Unassigned Line';
    const current = grouped.get(lineName) || { line: lineName, planned: 0, actual: 0 };
    current.planned += Number(item.planned_output ?? item.planned ?? 0);
    current.actual += Number(item.actual_output ?? item.actual ?? 0);
    grouped.set(lineName, current);
  }
  return Array.from(grouped.values());
}

function SectionCard({ title, subtitle, icon: Icon, rightSlot, children }) {
  return (
    <section className="rounded-2xl border border-slate-800/90 bg-slate-900/80 p-5 shadow-lg shadow-slate-950/50 backdrop-blur-sm sm:p-6">
      <div className="mb-5 flex flex-wrap items-start justify-between gap-3">
        <div className="flex items-center gap-3">
          {Icon ? (
            <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl border border-slate-700/80 bg-slate-800/80 text-cyan-400">
              <Icon className="h-4.5 w-4.5" />
            </div>
          ) : null}
          <div>
            <h2 className="text-base font-semibold tracking-tight text-slate-100">
              {title}
            </h2>
            {subtitle ? (
              <p className="text-xs text-slate-400">{subtitle}</p>
            ) : null}
          </div>
        </div>
        {rightSlot ? <div>{rightSlot}</div> : null}
      </div>
      {children}
    </section>
  );
}

function ChartTooltip({ active, payload, label }) {
  if (!active || !payload || payload.length === 0) return null;

  const planned = payload.find((entry) => entry.dataKey === 'planned')?.value ?? 0;
  const actual = payload.find((entry) => entry.dataKey === 'actual')?.value ?? 0;
  const variance = actual - planned;

  return (
    <div className="rounded-xl border border-slate-700 bg-slate-950/95 px-3.5 py-2.5 text-xs shadow-xl">
      <p className="mb-1.5 font-semibold text-slate-100">{label}</p>
      <div className="space-y-1 text-slate-300">
        <div className="flex items-center justify-between gap-5">
          <span className="flex items-center gap-1.5 text-slate-400">
            <span className="h-2 w-2 rounded-sm bg-slate-500" />
            Planned
          </span>
          <span className="font-mono font-medium text-slate-200">{planned}</span>
        </div>
        <div className="flex items-center justify-between gap-5">
          <span className="flex items-center gap-1.5 text-cyan-300">
            <span className="h-2 w-2 rounded-sm bg-cyan-400" />
            Actual
          </span>
          <span className="font-mono font-medium text-cyan-300">{actual}</span>
        </div>
        <div className="mt-1 border-t border-slate-800 pt-1 flex items-center justify-between gap-5">
          <span className="text-slate-400">Variance</span>
          <span
            className={`font-mono font-semibold ${
              variance >= 0 ? 'text-emerald-400' : 'text-amber-400'
            }`}
          >
            {variance >= 0 ? `+${variance}` : variance}
          </span>
        </div>
      </div>
    </div>
  );
}

export default function App() {
  const [data, setData] = useState({
    dashboard: null,
    machines: [],
    predictions: [],
    alerts: [],
    recommendations: [],
  });
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [error, setError] = useState(null);
  const [lastSyncedAt, setLastSyncedAt] = useState(null);

  const loadSnapshot = useCallback(async (isManualRefresh = false) => {
    if (isManualRefresh) {
      setRefreshing(true);
    } else {
      setLoading(true);
    }
    setError(null);

    try {
      const snapshot = await fetchFactoryGuardSnapshot();
      setData({
        dashboard: snapshot.dashboard ?? null,
        machines: unwrapList(snapshot.machines, ['machines']),
        predictions: unwrapList(snapshot.predictions, ['predictions']),
        alerts: unwrapList(snapshot.alerts, ['alerts']),
        recommendations: unwrapList(snapshot.recommendations, ['recommendations']),
      });
      setLastSyncedAt(new Date());
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Unable to reach FactoryGuard API');
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  }, []);

  useEffect(() => {
    loadSnapshot(false);
  }, [loadSnapshot]);

  const predictionsSorted = useMemo(() => {
    return [...data.predictions].sort(
      (a, b) => formatRiskScore(b.risk_score) - formatRiskScore(a.risk_score)
    );
  }, [data.predictions]);

  const chartData = useMemo(
    () => buildLineComparison(data.dashboard, data.machines),
    [data.dashboard, data.machines]
  );

  const kpis = useMemo(() => {
    const raw = data.dashboard?.kpis || data.dashboard || {};
    const computedHighRisk = predictionsSorted.filter((item) => {
      const tone = resolveRiskTone(item.risk_level, item.risk_score);
      return tone === 'orange' || tone === 'red';
    }).length;

    return {
      totalMachines: raw.total_machines ?? data.machines.length ?? 0,
      activeAlerts: raw.active_alerts ?? data.alerts.length ?? 0,
      highRiskMachines: raw.high_risk_machines ?? computedHighRisk,
      productionStatus: raw.production_status ?? 'Nominal',
    };
  }, [data.dashboard, data.machines.length, data.alerts.length, predictionsSorted]);

  const kpiCards = [
    {
      label: 'Total Machines',
      value: kpis.totalMachines,
      hint: 'Monitored assets online',
      icon: Cpu,
      accent: 'text-sky-400 bg-sky-500/10 border-sky-500/20',
    },
    {
      label: 'Active Alerts',
      value: kpis.activeAlerts,
      hint: '1-hour early warnings',
      icon: AlertTriangle,
      accent: 'text-amber-400 bg-amber-500/10 border-amber-500/20',
    },
    {
      label: 'High-Risk Machines',
      value: kpis.highRiskMachines,
      hint: 'Orange / Red risk tier',
      icon: ShieldAlert,
      accent: 'text-red-400 bg-red-500/10 border-red-500/20',
    },
  ];

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100">
      {/* Top Industrial Header */}
      <header className="sticky top-0 z-20 border-b border-slate-800/90 bg-slate-950/90 backdrop-blur-md">
        <div className="mx-auto flex max-w-7xl flex-wrap items-center justify-between gap-4 px-4 py-3.5 sm:px-6 lg:px-8">
          <div className="flex items-center gap-3">
            <div className="flex h-10 w-10 items-center justify-center rounded-xl border border-cyan-500/30 bg-cyan-500/10 text-cyan-400 shadow-inner">
              <Activity className="h-5 w-5" />
            </div>
            <div>
              <div className="flex items-center gap-2.5">
                <h1 className="text-lg font-bold tracking-tight text-slate-50">
                  FactoryGuard AI
                </h1>
                <span className="rounded-md border border-slate-700 bg-slate-900 px-2 py-0.5 font-mono text-[11px] font-medium text-cyan-300">
                  1-HOUR HORIZON
                </span>
              </div>
              <p className="text-xs text-slate-400">
                Predictive disruption risk, line throughput &amp; automated mitigation
              </p>
            </div>
          </div>

          <div className="flex flex-wrap items-center gap-2.5">
            <span
              className={`inline-flex items-center gap-1.5 rounded-full border px-2.5 py-1 text-[11px] font-medium ${
                USE_MOCK
                  ? 'border-amber-500/30 bg-amber-500/10 text-amber-300'
                  : 'border-emerald-500/30 bg-emerald-500/10 text-emerald-300'
              }`}
              title={USE_MOCK ? 'Serving src/services/mock.js' : `Connected to ${API_BASE_URL}`}
            >
              {USE_MOCK ? (
                <WifiOff className="h-3.5 w-3.5" />
              ) : (
                <Wifi className="h-3.5 w-3.5" />
              )}
              {USE_MOCK ? 'MOCK MODE' : `LIVE · ${API_BASE_URL}`}
            </span>

            {lastSyncedAt ? (
              <span className="hidden font-mono text-[11px] text-slate-500 sm:inline">
                Synced {lastSyncedAt.toLocaleTimeString()}
              </span>
            ) : null}

            <button
              type="button"
              onClick={() => loadSnapshot(true)}
              disabled={loading || refreshing}
              className="inline-flex items-center gap-1.5 rounded-lg border border-slate-700 bg-slate-900 px-3 py-1.5 text-xs font-medium text-slate-200 transition hover:border-slate-600 hover:bg-slate-800 disabled:cursor-not-allowed disabled:opacity-60"
            >
              <RefreshCw
                className={`h-3.5 w-3.5 ${refreshing ? 'animate-spin text-cyan-400' : ''}`}
              />
              Refresh
            </button>
          </div>
        </div>
      </header>

      {/* Main Single-Page Scrolling Content */}
      <main className="mx-auto max-w-7xl space-y-6 px-4 py-6 sm:px-6 lg:px-8">
        {error ? (
          <div className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-red-500/35 bg-red-500/10 px-4 py-3 text-sm text-red-200">
            <div>
              <span className="font-semibold">Connection error:</span> {error}
            </div>
            <button
              type="button"
              onClick={() => loadSnapshot(true)}
              className="rounded-lg border border-red-400/40 bg-red-500/20 px-3 py-1 text-xs font-semibold text-red-100 hover:bg-red-500/30"
            >
              Retry
            </button>
          </div>
        ) : null}

        {/* 1) KPI Row */}
        <section aria-label="Key Performance Indicators" className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
          {loading
            ? Array.from({ length: 4 }).map((_, index) => (
                <div
                  key={index}
                  className="h-28 animate-pulse rounded-2xl border border-slate-800 bg-slate-900/80 p-5"
                />
              ))
            : (
              <>
                {kpiCards.map((card) => {
                  const Icon = card.icon;
                  return (
                    <div
                      key={card.label}
                      className="rounded-2xl border border-slate-800/90 bg-slate-900/80 p-5 shadow-lg shadow-slate-950/50"
                    >
                      <div className="flex items-start justify-between">
                        <p className="text-xs font-medium uppercase tracking-wider text-slate-400">
                          {card.label}
                        </p>
                        <span
                          className={`flex h-8 w-8 items-center justify-center rounded-lg border ${card.accent}`}
                        >
                          <Icon className="h-4 w-4" />
                        </span>
                      </div>
                      <p className="mt-2 font-mono text-3xl font-bold tracking-tight text-slate-50">
                        {card.value}
                      </p>
                      <p className="mt-1 text-xs text-slate-500">{card.hint}</p>
                    </div>
                  );
                })}

                {/* 4th KPI Card: Production Status */}
                <div className="rounded-2xl border border-slate-800/90 bg-slate-900/80 p-5 shadow-lg shadow-slate-950/50">
                  <div className="flex items-start justify-between">
                    <p className="text-xs font-medium uppercase tracking-wider text-slate-400">
                      Production Status
                    </p>
                    <span className="flex h-8 w-8 items-center justify-center rounded-lg border border-cyan-500/20 bg-cyan-500/10 text-cyan-400">
                      <Activity className="h-4 w-4" />
                    </span>
                  </div>
                  <div className="mt-3">
                    <ProductionStatusBadge status={kpis.productionStatus} />
                  </div>
                  <p className="mt-2.5 text-xs text-slate-500">
                    Plant-wide 1-hour outlook
                  </p>
                </div>
              </>
            )}
        </section>

        {/* 2) Planned vs Actual Bar Chart */}
        <SectionCard
          title="Planned vs Actual Output"
          subtitle="Hourly unit throughput across active production lines"
          icon={BarChart3}
          rightSlot={
            <span className="rounded-md border border-slate-800 bg-slate-950/80 px-2.5 py-1 font-mono text-[11px] text-slate-400">
              Units / Hr
            </span>
          }
        >
          {loading ? (
            <LoadingBlock rows={1} heightClass="h-72" />
          ) : chartData.length === 0 ? (
            <EmptyState
              title="No production comparison data"
              description="Planned vs. actual line metrics will appear here once telemetry is reported."
            />
          ) : (
            <div className="h-72 w-full">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart
                  data={chartData}
                  margin={{ top: 8, right: 16, left: -8, bottom: 4 }}
                  barGap={6}
                >
                  <CartesianGrid
                    strokeDasharray="3 3"
                    stroke="#1e293b"
                    vertical={false}
                  />
                  <XAxis
                    dataKey="line"
                    tick={{ fill: '#94a3b8', fontSize: 12 }}
                    axisLine={{ stroke: '#334155' }}
                    tickLine={false}
                  />
                  <YAxis
                    tick={{ fill: '#94a3b8', fontSize: 12 }}
                    axisLine={false}
                    tickLine={false}
                  />
                  <Tooltip
                    content={<ChartTooltip />}
                    cursor={{ fill: 'rgba(148, 163, 184, 0.08)' }}
                  />
                  <Legend
                    wrapperStyle={{ fontSize: '12px', color: '#cbd5e1', paddingTop: '8px' }}
                  />
                  <Bar
                    dataKey="planned"
                    name="Planned"
                    fill="#64748b"
                    radius={[5, 5, 0, 0]}
                    maxBarSize={38}
                  />
                  <Bar
                    dataKey="actual"
                    name="Actual"
                    fill="#22d3ee"
                    radius={[5, 5, 0, 0]}
                    maxBarSize={38}
                  />
                </BarChart>
              </ResponsiveContainer>
            </div>
          )}
        </SectionCard>

        {/* 3) Machine Risk Table */}
        <SectionCard
          title="Machine Risk Assessment"
          subtitle="1-hour failure & slowdown risk predictions sorted by severity"
          icon={Cpu}
          rightSlot={
            <span className="font-mono text-xs text-slate-400">
              {predictionsSorted.length} machines scored
            </span>
          }
        >
          {loading ? (
            <LoadingBlock rows={5} heightClass="h-11" />
          ) : predictionsSorted.length === 0 ? (
            <EmptyState
              title="No machine risk predictions"
              description="Risk scores and contributing telemetry factors will populate when predictions are available."
            />
          ) : (
            <div className="overflow-x-auto rounded-xl border border-slate-800/90">
              <table className="min-w-full divide-y divide-slate-800 text-left text-sm">
                <thead className="bg-slate-950/75 text-[11px] font-semibold uppercase tracking-wider text-slate-400">
                  <tr>
                    <th scope="col" className="px-4 py-3">
                      Machine
                    </th>
                    <th scope="col" className="px-4 py-3">
                      Line
                    </th>
                    <th scope="col" className="px-4 py-3">
                      Risk Score
                    </th>
                    <th scope="col" className="px-4 py-3">
                      Risk Level
                    </th>
                    <th scope="col" className="px-4 py-3">
                      Top Factors
                    </th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-800/80 bg-slate-900/40">
                  {predictionsSorted.map((row, idx) => {
                    const score = formatRiskScore(row.risk_score);
                    const factors = Array.isArray(row.top_factors)
                      ? row.top_factors
                      : row.top_factors
                      ? [String(row.top_factors)]
                      : [];

                    return (
                      <tr
                        key={row.machine_id || row.machine || idx}
                        className="transition-colors hover:bg-slate-800/45"
                      >
                        <td className="whitespace-nowrap px-4 py-3.5 font-mono text-xs font-semibold text-slate-100">
                          {row.machine || row.machine_id}
                        </td>
                        <td className="whitespace-nowrap px-4 py-3.5 text-xs text-slate-300">
                          {row.line || '—'}
                        </td>
                        <td className="whitespace-nowrap px-4 py-3.5">
                          <div className="flex items-center gap-2.5">
                            <span className="w-9 font-mono text-xs font-semibold text-slate-100">
                              {score}%
                            </span>
                            <div className="h-1.5 w-20 overflow-hidden rounded-full bg-slate-800">
                              <div
                                className={`h-full rounded-full ${getRiskBarColor(
                                  row.risk_level,
                                  score
                                )}`}
                                style={{ width: `${Math.min(100, Math.max(0, score))}%` }}
                              />
                            </div>
                          </div>
                        </td>
                        <td className="whitespace-nowrap px-4 py-3.5">
                          <RiskLevelBadge level={row.risk_level} score={score} />
                        </td>
                        <td className="px-4 py-3.5">
                          {factors.length === 0 ? (
                            <span className="text-xs text-slate-500">No dominant factors</span>
                          ) : (
                            <div className="flex flex-wrap gap-1.5">
                              {factors.map((factor, fIdx) => (
                                <span
                                  key={fIdx}
                                  className="rounded-md border border-slate-700/80 bg-slate-800/90 px-2 py-0.5 text-[11px] text-slate-300"
                                >
                                  {factor}
                                </span>
                              ))}
                            </div>
                          )}
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          )}
        </SectionCard>

        {/* 4) Early-Warning Alerts & 5) AI Recommendations */}
        <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
          {/* 4) Early-Warning Alerts List */}
          <SectionCard
            title="Early-Warning Alerts"
            subtitle="Detected anomalies threatening the next 1-hour production window"
            icon={AlertTriangle}
            rightSlot={
              <span className="font-mono text-xs text-slate-400">
                {data.alerts.length} active
              </span>
            }
          >
            {loading ? (
              <LoadingBlock rows={4} heightClass="h-20" />
            ) : data.alerts.length === 0 ? (
              <EmptyState
                title="No active early-warning alerts"
                description="All monitored equipment is operating within normal 1-hour tolerance bands."
              />
            ) : (
              <ul className="space-y-3">
                {data.alerts.map((alert, idx) => (
                  <li
                    key={alert.id || `${alert.machine}-${idx}`}
                    className="rounded-xl border border-slate-800 bg-slate-950/60 p-4 transition-colors hover:border-slate-700"
                  >
                    <div className="flex flex-wrap items-center justify-between gap-2">
                      <div className="flex flex-wrap items-center gap-2">
                        <SeverityBadge value={alert.severity} />
                        <span className="text-sm font-semibold text-slate-100">
                          {alert.disruption_type || 'Anomaly Detected'}
                        </span>
                      </div>
                      <span className="rounded-md border border-slate-800 bg-slate-900 px-2 py-0.5 font-mono text-[11px] font-medium text-cyan-300">
                        {alert.machine || 'Unknown Machine'}
                      </span>
                    </div>
                    <p className="mt-2 text-xs leading-relaxed text-slate-300">
                      {alert.explanation || 'No explanation provided.'}
                    </p>
                  </li>
                ))}
              </ul>
            )}
          </SectionCard>

          {/* 5) AI Recommendations List */}
          <SectionCard
            title="AI Recommendations"
            subtitle="Prioritized corrective actions generated from live risk signals"
            icon={Bot}
            rightSlot={
              <span className="inline-flex items-center gap-1 font-mono text-xs text-cyan-300">
                <Sparkles className="h-3.5 w-3.5" />
                {data.recommendations.length} actions
              </span>
            }
          >
            {loading ? (
              <LoadingBlock rows={4} heightClass="h-16" />
            ) : data.recommendations.length === 0 ? (
              <EmptyState
                title="No AI recommendations"
                description="Actionable mitigation steps will appear automatically when risks or disruptions are detected."
              />
            ) : (
              <ul className="space-y-3">
                {data.recommendations.map((rec, idx) => (
                  <li
                    key={rec.id || idx}
                    className="flex items-start justify-between gap-4 rounded-xl border border-slate-800 bg-slate-950/60 p-4 transition-colors hover:border-slate-700"
                  >
                    <div className="flex items-start gap-3">
                      <span className="mt-0.5 flex h-6 w-6 shrink-0 items-center justify-center rounded-md border border-slate-800 bg-slate-900 font-mono text-[11px] font-semibold text-slate-400">
                        {idx + 1}
                      </span>
                      <p className="text-xs leading-relaxed text-slate-200 sm:text-sm sm:leading-snug">
                        {rec.action}
                      </p>
                    </div>
                    <div className="shrink-0">
                      <SeverityBadge value={rec.priority} />
                    </div>
                  </li>
                ))}
              </ul>
            )}
          </SectionCard>
        </div>
      </main>
    </div>
  );
}
