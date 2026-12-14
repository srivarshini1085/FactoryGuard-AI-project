/**
 * Mock payloads in the exact FactoryGuard AI backend API shape:
 * - dashboard
 * - machines
 * - predictions
 * - alerts
 * - recommendations
 */

export const mockDashboard = {
  kpis: {
    total_machines: 12,
    active_alerts: 5,
    high_risk_machines: 3,
    production_status: 'At Risk',
  },
  production_comparison: [
    { line: 'Line A · Stamping', planned: 420, actual: 404 },
    { line: 'Line B · CNC', planned: 350, actual: 286 },
    { line: 'Line C · Welding', planned: 510, actual: 498 },
    { line: 'Line D · Assembly', planned: 480, actual: 412 },
    { line: 'Line E · Packaging', planned: 600, actual: 589 },
  ],
  window: 'Next 1 Hour',
  last_updated: '2026-12-14T14:00:00Z',
};

export const mockMachines = [
  {
    id: 'M-101',
    machine: 'Hydraulic-Press-01',
    line: 'Line A · Stamping',
    status: 'running',
    planned_output: 210,
    actual_output: 205,
  },
  {
    id: 'M-102',
    machine: 'CNC-Lathe-02',
    line: 'Line B · CNC',
    status: 'warning',
    planned_output: 180,
    actual_output: 138,
  },
  {
    id: 'M-103',
    machine: 'CNC-Mill-04',
    line: 'Line B · CNC',
    status: 'warning',
    planned_output: 170,
    actual_output: 148,
  },
  {
    id: 'M-104',
    machine: 'Spot-Welder-03',
    line: 'Line C · Welding',
    status: 'running',
    planned_output: 260,
    actual_output: 256,
  },
  {
    id: 'M-105',
    machine: 'Robotic-Arm-07',
    line: 'Line D · Assembly',
    status: 'degraded',
    planned_output: 240,
    actual_output: 194,
  },
  {
    id: 'M-106',
    machine: 'Conveyor-Drive-02',
    line: 'Line D · Assembly',
    status: 'running',
    planned_output: 240,
    actual_output: 218,
  },
  {
    id: 'M-107',
    machine: 'Auto-Packer-01',
    line: 'Line E · Packaging',
    status: 'running',
    planned_output: 300,
    actual_output: 296,
  },
  {
    id: 'M-108',
    machine: 'Palletizer-02',
    line: 'Line E · Packaging',
    status: 'running',
    planned_output: 300,
    actual_output: 293,
  },
];

export const mockPredictions = [
  {
    machine_id: 'M-102',
    machine: 'CNC-Lathe-02',
    line: 'Line B · CNC',
    risk_score: 88,
    risk_level: 'red',
    top_factors: ['Spindle Vibration +42%', 'Bearing Temp 84°C', 'Tool Wear Drift'],
  },
  {
    machine_id: 'M-105',
    machine: 'Robotic-Arm-07',
    line: 'Line D · Assembly',
    risk_score: 74,
    risk_level: 'orange',
    top_factors: ['Axis-3 Torque Spike', 'Servo Current Variance', 'Cycle Lag +11%'],
  },
  {
    machine_id: 'M-103',
    machine: 'CNC-Mill-04',
    line: 'Line B · CNC',
    risk_score: 68,
    risk_level: 'orange',
    top_factors: ['Coolant Pressure Drop', 'Feed Motor Temp', 'Surface Chatter'],
  },
  {
    machine_id: 'M-106',
    machine: 'Conveyor-Drive-02',
    line: 'Line D · Assembly',
    risk_score: 49,
    risk_level: 'amber',
    top_factors: ['Belt Tension Drift', 'Gearbox Harmonics'],
  },
  {
    machine_id: 'M-101',
    machine: 'Hydraulic-Press-01',
    line: 'Line A · Stamping',
    risk_score: 41,
    risk_level: 'amber',
    top_factors: ['Oil Viscosity Dip', 'Cycle Peak Pressure'],
  },
  {
    machine_id: 'M-104',
    machine: 'Spot-Welder-03',
    line: 'Line C · Welding',
    risk_score: 18,
    risk_level: 'green',
    top_factors: ['Electrode Temp Nominal', 'Power Draw Stable'],
  },
  {
    machine_id: 'M-107',
    machine: 'Auto-Packer-01',
    line: 'Line E · Packaging',
    risk_score: 14,
    risk_level: 'green',
    top_factors: ['Seal Temp Nominal', 'Pneumatic Pressure OK'],
  },
  {
    machine_id: 'M-108',
    machine: 'Palletizer-02',
    line: 'Line E · Packaging',
    risk_score: 11,
    risk_level: 'green',
    top_factors: ['Load Balance Optimal', 'Sensor Health 99%'],
  },
];

export const mockAlerts = [
  {
    id: 'ALT-101',
    severity: 'critical',
    disruption_type: 'Thermal & Vibration Anomaly',
    machine: 'CNC-Lathe-02',
    explanation:
      'Spindle bearing temperature rose +14°C above rolling baseline with sustained 4.8 mm/s RMS vibration; 1-hour seizure risk elevated.',
  },
  {
    id: 'ALT-102',
    severity: 'high',
    disruption_type: 'Servo Torque Overload',
    machine: 'Robotic-Arm-07',
    explanation:
      'Axis-3 servo draw exceeded 92% rated torque during pick-and-place transitions, causing 19% hourly throughput shortfall on Line D.',
  },
  {
    id: 'ALT-103',
    severity: 'high',
    disruption_type: 'Coolant Flow Degradation',
    machine: 'CNC-Mill-04',
    explanation:
      'Manifold pressure dropped 18% over the last 20 minutes, increasing thermal expansion risk on high-tolerance aluminum cuts.',
  },
  {
    id: 'ALT-104',
    severity: 'medium',
    disruption_type: 'Mechanical Slippage Drift',
    machine: 'Conveyor-Drive-02',
    explanation:
      'Encoder speed delta indicates minor belt slip under peak assembly load; monitor before next shift handoff.',
  },
  {
    id: 'ALT-105',
    severity: 'medium',
    disruption_type: 'Hydraulic Pressure Variance',
    machine: 'Hydraulic-Press-01',
    explanation:
      'Return stroke pressure oscillation detected; oil viscosity approaching lower threshold.',
  },
];

export const mockRecommendations = [
  {
    id: 'REC-201',
    action:
      'Throttle CNC-Lathe-02 feed rate by 15% and trigger spindle lubrication purge before the next batch cycle.',
    priority: 'critical',
  },
  {
    id: 'REC-202',
    action:
      'Reroute 20% of Line D assembly sub-tasks to parallel station and inspect Robotic-Arm-07 Axis-3 gearbox.',
    priority: 'high',
  },
  {
    id: 'REC-203',
    action:
      'Clean CNC-Mill-04 coolant intake filter and verify pump pressure regulator at next 10-minute micro-stop.',
    priority: 'high',
  },
  {
    id: 'REC-204',
    action:
      'Schedule belt tension calibration for Conveyor-Drive-02 during planned shift changeover.',
    priority: 'medium',
  },
  {
    id: 'REC-205',
    action:
      'Top up ISO VG 46 hydraulic fluid reservoir on Hydraulic-Press-01 to stabilize return cycle pressure.',
    priority: 'low',
  },
];
