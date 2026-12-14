import React from 'react';

const RISK_LEVEL_STYLES = {
  green: {
    badge: 'bg-emerald-500/15 text-emerald-300 border-emerald-500/30',
    dot: 'bg-emerald-400',
    bar: 'bg-emerald-500',
    label: 'Low (Green)',
  },
  amber: {
    badge: 'bg-amber-500/15 text-amber-300 border-amber-500/30',
    dot: 'bg-amber-400',
    bar: 'bg-amber-500',
    label: 'Moderate (Amber)',
  },
  orange: {
    badge: 'bg-orange-500/15 text-orange-300 border-orange-500/30',
    dot: 'bg-orange-400',
    bar: 'bg-orange-500',
    label: 'High (Orange)',
  },
  red: {
    badge: 'bg-red-500/15 text-red-300 border-red-500/30',
    dot: 'bg-red-400',
    bar: 'bg-red-500',
    label: 'Critical (Red)',
  },
};

export function resolveRiskTone(riskLevel, riskScore = 0) {
  const level = String(riskLevel || '').trim().toLowerCase();
  if (level === 'green' || level === 'low') return 'green';
  if (level === 'amber' || level === 'medium' || level === 'moderate') return 'amber';
  if (level === 'orange' || level === 'high' || level === 'elevated') return 'orange';
  if (level === 'red' || level === 'critical' || level === 'severe') return 'red';

  const normalizedScore = riskScore <= 1 ? riskScore * 100 : riskScore;
  if (normalizedScore >= 80) return 'red';
  if (normalizedScore >= 60) return 'orange';
  if (normalizedScore >= 35) return 'amber';
  return 'green';
}

export function RiskLevelBadge({ level, score }) {
  const tone = resolveRiskTone(level, score);
  const style = RISK_LEVEL_STYLES[tone];

  return (
    <span
      className={`inline-flex items-center gap-1.5 rounded-full border px-2.5 py-0.5 text-xs font-medium tracking-wide ${style.badge}`}
    >
      <span className={`h-1.5 w-1.5 rounded-full ${style.dot}`} />
      {style.label}
    </span>
  );
}

export function getRiskBarColor(level, score) {
  return RISK_LEVEL_STYLES[resolveRiskTone(level, score)].bar;
}

const SEVERITY_STYLES = {
  critical: 'bg-red-500/15 text-red-300 border-red-500/35',
  high: 'bg-orange-500/15 text-orange-300 border-orange-500/35',
  medium: 'bg-amber-500/15 text-amber-300 border-amber-500/35',
  low: 'bg-emerald-500/15 text-emerald-300 border-emerald-500/35',
};

export function SeverityBadge({ value }) {
  const key = String(value || 'medium').trim().toLowerCase();
  const cls = SEVERITY_STYLES[key] || 'bg-slate-800 text-slate-300 border-slate-700';

  return (
    <span
      className={`inline-flex items-center rounded-md border px-2 py-0.5 text-[11px] font-semibold uppercase tracking-wider ${cls}`}
    >
      {value || 'unknown'}
    </span>
  );
}

export function ProductionStatusBadge({ status }) {
  const normalized = String(status || '').trim().toLowerCase();
  let cls = 'bg-slate-800 text-slate-200 border-slate-700';
  let dot = 'bg-slate-400';

  if (normalized.includes('track') || normalized.includes('normal') || normalized.includes('optimal')) {
    cls = 'bg-emerald-500/15 text-emerald-300 border-emerald-500/30';
    dot = 'bg-emerald-400';
  } else if (normalized.includes('risk') || normalized.includes('warn') || normalized.includes('degrad')) {
    cls = 'bg-amber-500/15 text-amber-300 border-amber-500/30';
    dot = 'bg-amber-400';
  } else if (normalized.includes('halt') || normalized.includes('crit') || normalized.includes('down')) {
    cls = 'bg-red-500/15 text-red-300 border-red-500/30';
    dot = 'bg-red-400';
  }

  return (
    <span className={`inline-flex items-center gap-2 rounded-full border px-3 py-1 text-xs font-semibold ${cls}`}>
      <span className={`h-2 w-2 rounded-full ${dot}`} />
      {status || 'Unknown'}
    </span>
  );
}
