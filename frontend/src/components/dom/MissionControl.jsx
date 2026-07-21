import React, { useEffect, useState, useMemo } from 'react'
import { useStore } from '../../store/useStore'
import { apiService } from '../../services/apiService'
import { streamingService } from '../../services/streamingService'
import {
  ResponsiveContainer,
  AreaChart,
  Area,
  XAxis,
  YAxis,
  Tooltip,
  BarChart,
  Bar,
  LineChart,
  Line
} from 'recharts'
import { 
  Shield,
  Clock, 
  Compass, 
  Database, 
  Thermometer, 
  Layers, 
  ChevronLeft, 
  ChevronRight,
  AlertTriangle,
  Users,
  FileText,
  Heart,
  RefreshCw,
  Settings,
  Bell,
  Search
} from 'lucide-react'

// Mock Assets hierarchy database (as cached fallback)
const FALLBACK_HIERARCHY = {
  tanks: [
    { id: 'TANK-01', name: 'Feedstock Storage (Tank-01)', status: 'NOMINAL', temp: '24.1°C', pressure: '1.0 bar', vibration: '0.2 mm/s', health: 99, rul: '45,000 Hours (99%)', risk: '0.1%', last: '2026-07-02', fail: 'None', action: 'Routine scheduled check next quarter.', zone_id: 'Zone A - Catalyst' },
    { id: 'TANK-02', name: 'Catalyst Pre-Heater (Tank-02)', status: 'NOMINAL', temp: '110.5°C', pressure: '4.2 bar', vibration: '1.1 mm/s', health: 98, rul: '32,000 Hours (95%)', risk: '0.2%', last: '2026-07-05', fail: 'None', action: 'Routine cleaning on next turnaround.', zone_id: 'Zone A - Catalyst' },
    { id: 'TANK-03', name: 'Quench Separator (Tank-03)', status: 'NOMINAL', temp: '42.8°C', pressure: '2.1 bar', vibration: '0.8 mm/s', health: 99, rul: '38,000 Hours (97%)', risk: '0.1%', last: '2026-07-08', fail: 'None', action: 'Monitor level control valve performance.', zone_id: 'Zone C - Tank-04' },
    { id: 'TANK-04', name: 'Thermal Reactor Vessel (Tank-04)', status: 'CRITICAL', temp: '142.4°C', pressure: '24.8 bar', vibration: '11.4 mm/s', health: 21, rul: '180 Hours (2.1%)', risk: '94.2%', last: '2026-07-15', fail: 'Thermal runaway leading to core structural rupture', action: 'Emergency bypass: Trigger auxiliary cooling valves in Zone C and depressurize catalyst core.', zone_id: 'Zone C - Tank-04' }
  ],
  pumps: [
    { id: 'PUMP-01', name: 'Catalyst Feed Pump (Pump-01)', status: 'NOMINAL', temp: '38.2°C', pressure: '6.2 bar', vibration: '1.2 mm/s', health: 99, rul: '28,000 Hours (98%)', risk: '0.1%', last: '2026-06-15', fail: 'None', action: 'Inspect seal oil pot level.', zone_id: 'Zone A - Catalyst' },
    { id: 'PUMP-02', name: 'Recycle Gas Compressor (Pump-02)', status: 'NOMINAL', temp: '55.1°C', pressure: '12.8 bar', vibration: '2.4 mm/s', health: 97, rul: '18,500 Hours (91%)', risk: '0.3%', last: '2026-06-20', fail: 'None', action: 'Log motor windings insulation resistance.', zone_id: 'Zone B - Rig-12' },
    { id: 'PUMP-03', name: 'Cooling Water Circulator (Pump-03)', status: 'NOMINAL', temp: '32.4°C', pressure: '3.5 bar', vibration: '1.4 mm/s', health: 99, rul: '22,000 Hours (97%)', risk: '0.1%', last: '2026-06-25', fail: 'None', action: 'Check discharge strainer differential pressure.', zone_id: 'Zone B - Rig-12' },
    { id: 'PUMP-06', name: 'Rig-12 Hydraulic Pump (Pump-06)', status: 'WARNING', temp: '88.2°C', pressure: '4.8 bar', vibration: '7.8 mm/s', health: 68, rul: '4,200 Hours (68.1%)', risk: '14.2%', last: '2026-06-22', fail: 'Vibration displacement misalignment', action: 'Calibrate pump shaft alignment and grease motor bearing housings.', zone_id: 'Zone B - Rig-12' }
  ],
  pipelines: [
    { id: 'PIPE-A', name: 'Main Catalyst Inlet Pipe-A', status: 'NOMINAL', temp: '342.1°C', pressure: '14.2 bar', vibration: '2.4 mm/s', health: 98, rul: '18,400 Hours', risk: '0.1%', last: '2026-07-10', fail: 'None', action: 'Schedule ultrasonic thickness testing.', zone_id: 'Zone A - Catalyst' },
    { id: 'PIPE-B', name: 'Zone B Compressors Header Line-B', status: 'NOMINAL', temp: '45.1°C', pressure: '2.1 bar', vibration: '1.8 mm/s', health: 99, rul: '24,000 Hours', risk: '0.4%', last: '2026-06-22', fail: 'None', action: 'Check hanger support springs deflection.', zone_id: 'Zone B - Rig-12' }
  ],
  valves: [
    { id: 'VALVE-01', name: 'Emergency Depressurization Valve-01', status: 'NOMINAL', temp: '38.2°C', pressure: '14.2 bar', vibration: '0.1 mm/s', health: 99, rul: '50,000 Hours', risk: '0.1%', last: '2026-07-10', fail: 'None', action: 'Stroke-test valve during next maintenance shut-down.', zone_id: 'Zone C - Tank-04' },
    { id: 'VALVE-12', name: 'Aux Cooling Bypass Valve-12', status: 'WARNING', temp: '82.5°C', pressure: '4.8 bar', vibration: '3.1 mm/s', health: 74, rul: '8,400 Hours', risk: '8.4%', last: '2026-07-12', fail: 'Actuator diaphragm minor leakage', action: 'Replace valve actuator diaphragm at next opportunity.', zone_id: 'Zone C - Tank-04' }
  ]
}

// Fallback Sensors
const FALLBACK_SENSORS = [
  { id: 'SNSR-T104', location: 'Zone C - Tank-04', type: 'Thermal', val: 142.4, unit: '°C', status: 'CRITICAL', health: 91, trend: 'UP', calib: 'VALIDATED (2026-07-01)', parent: 'TANK-04' },
  { id: 'SNSR-P104', location: 'Zone C - Tank-04', type: 'Pressure', val: 24.8, unit: 'bar', status: 'CRITICAL', health: 94, trend: 'STABLE', calib: 'VALIDATED (2026-07-01)', parent: 'TANK-04' },
  { id: 'SNSR-V120', location: 'Zone B - Rig-12', type: 'Vibration', val: 7.8, unit: 'mm/s', status: 'WARNING', health: 82, trend: 'UP', calib: 'WARNING (Vibe calibration drift)', parent: 'PUMP-06' },
  { id: 'SNSR-T202', location: 'Zone B - Rig-12', type: 'Thermal', val: 88.2, unit: '°C', status: 'WARNING', health: 85, trend: 'STABLE', calib: 'VALIDATED (2026-06-15)', parent: 'PUMP-06' },
  { id: 'SNSR-G301', location: 'Zone A - Catalyst', type: 'Gas Lvl', val: 12.4, unit: 'ppm', status: 'NOMINAL', health: 99, trend: 'DOWN', calib: 'VALIDATED (2026-07-05)', parent: 'TANK-01' },
  { id: 'SNSR-C01A', location: 'Zone A - Catalyst', type: 'Pressure', val: 14.2, unit: 'bar', status: 'NOMINAL', health: 99, trend: 'STABLE', calib: 'VALIDATED (2026-07-05)', parent: 'CORE-01' },
  { id: 'SNSR-T01A', location: 'Zone A - Catalyst', type: 'Thermal', val: 342.1, unit: '°C', status: 'NOMINAL', health: 98, trend: 'UP', calib: 'VALIDATED (2026-07-05)', parent: 'CORE-01' },
  { id: 'SNSR-V01B', location: 'Zone B - Shaft', type: 'Vibration', val: 1.8, unit: 'mm/s', status: 'NOMINAL', health: 99, trend: 'STABLE', calib: 'VALIDATED (2026-06-20)', parent: 'PUMP-02' },
  { id: 'SNSR-E404', location: 'Zone D - Elec Sub', type: 'Current', val: 412.5, unit: 'A', status: 'NOMINAL', health: 97, trend: 'STABLE', calib: 'VALIDATED (2026-07-10)', parent: 'SUB-04' },
  { id: 'SNSR-T404', location: 'Zone D - Elec Sub', type: 'Thermal', val: 38.6, unit: '°C', status: 'NOMINAL', health: 99, trend: 'DOWN', calib: 'VALIDATED (2026-07-10)', parent: 'SUB-04' }
]

// Fallback Timeline
const FALLBACK_TIMELINE = [
  { id: 101, time: '08:45 (Predicted)', category: 'predicted', title: 'Electrical Substation over-load', zone: 'Zone D - Substation 4', conf: '99.2%', risk: 'WARNING', text: 'Bypass auxiliary load transformers and inspect breaker coils.', action: 'Deploy maintenance crew for load shedding sequence.', timeToInc: '14 Hours' },
  { id: 102, time: '08:35 (Predicted)', category: 'predicted', title: 'Cooling fluid filter clog', zone: 'Zone B - Node-06 Compressor', conf: '88.4%', risk: 'WARNING', text: 'Calibrate pump shaft alignment and clear fluid strainer.', action: 'Activate filter backwash valves remotely.', timeToInc: '3.5 Hours' },
  { id: 1, time: '08:24', category: 'past', title: 'Reactor stabilized', zone: 'Zone C - Tank-04', conf: '100%', risk: 'NOMINAL', text: 'Core temperature cooled below 120°C. Pressure returned to 14.2 bar.', action: 'Coolant circulation active. Safety risk coefficient dropped to 0.1%. Hot work permit paused.', timeToInc: 'N/A' },
  { id: 2, time: '08:22', category: 'past', title: 'Supervisor Alert Sent', zone: 'Zone C - Tank-04', conf: '100%', risk: 'WARNING', text: 'Smart wearables notified. Safety operators dispatched to Zone C.', action: 'Supervisor smart-watch bands vibrated with action checklist: Verify Valve C3 override.', timeToInc: 'N/A' }
]

// Fallback Risks List
const FALLBACK_RISKS = [
  { 
    id: 'RSK-104', 
    type: 'Thermal Runaway Risk', 
    risk_level: 'CRITICAL', 
    confidence: '94.2%', 
    zone_id: 'Zone C - Tank-04', 
    rule_name: 'Extreme Heat & PTW Coexistence',
    root_cause: 'Coexistence of active permit #804 (Hot Work) in Zone C with reactor temperature exceeding critical threshold limit of 130°C.',
    factors: [
      { name: 'Reactor Temperature (SNSR-T104)', val: '142.4°C', weight: 'High' },
      { name: 'Reactor Pressure (SNSR-P104)', val: '24.8 bar', weight: 'High' },
      { name: 'PTW Hot Work Permit #804', val: 'Active', weight: 'Medium' }
    ],
    similar_incidents: 'OISD Core Overheat Incident Case #14 (2024)',
    regulations: 'OISD-STD-105 Clause 4.2.1 (Thermal Envelope permits)',
    actions: 'Engage emergency auxiliary bypass line Valve-12. Shift coolant circulation to 100%. Pause active permit #804.',
    evidence: [
      { source: 'SNSR-T104', timestamp: '08:13:02', confidence: '99%', status: 'PERSISTED' },
      { source: 'SNSR-P104', timestamp: '08:15:10', confidence: '99%', status: 'PERSISTED' },
      { source: 'PTW-804', timestamp: '07:30:00', confidence: '100%', status: 'ACTIVE_PERMIT' }
    ],
    pipeline_stage: 6
  },
  { 
    id: 'RSK-202', 
    type: 'Vibration Misalignment Threat', 
    risk_level: 'WARNING', 
    confidence: '88.4%', 
    zone_id: 'Zone B - Rig-12', 
    rule_name: 'Motor Bearing Wear Prediction',
    root_cause: 'Pump shaft displacement vibration registered 7.8 mm/s against warning limit of 6.0 mm/s. Bearing housing temperature is rising.',
    factors: [
      { name: 'Pump Vibration (SNSR-V120)', val: '7.8 mm/s', weight: 'High' },
      { name: 'Bearing Temp (SNSR-T202)', val: '88.2°C', weight: 'Medium' }
    ],
    similar_incidents: 'Sector B Compressor Trip Event #02 (2025)',
    regulations: 'API 610 standards on rotor-dynamics constraints',
    actions: 'Grease motor bearing housings and schedule vibration alignment calibration.',
    evidence: [
      { source: 'SNSR-V120', timestamp: '08:17:40', confidence: '98%', status: 'PERSISTED' },
      { source: 'SNSR-T202', timestamp: '08:18:12', confidence: '99%', status: 'PERSISTED' }
    ],
    pipeline_stage: 4
  }
]

// Fallback Workers list
const FALLBACK_WORKERS = [
  { id: 'W-124', name: 'R. Madhu', role: 'Safety Operator', zone: 'Zone C - Tank-04', device: 'Smartband #124', permit: 'PTW-804 (Hot Work)', tasks: 'Vessel thermal gantry sweep', hazards: 'Reactor Core Thermal runaway risk envelope', ppe: 'CONFIRMED: Smartband, Helmet, Respirator active.' },
  { id: 'W-106', name: 'K. Kaushik', role: 'Maintenance Lead', zone: 'Zone B - Rig-12', device: 'Smartband #106', permit: 'PTW-612 (Cold Work)', tasks: 'Pump realignment sequence', hazards: 'Vibration displacement mechanical hazard', ppe: 'CONFIRMED: Smartband, Goggles, Safety harness active.' }
]

// Historical Incidents database
const HISTORICAL_INCIDENTS = [
  { name: 'OISD Core Overheat Incident Case #14', score: '94%', location: 'Sector C - Tank-04', year: '2024', outcome: 'Emergency Depressurization triggered; core cooled without rupture.', lessons: 'Automate auxiliary bypass logic to trigger within 400ms.' },
  { name: 'Zone B Gasket Failure Case #08', score: '72%', location: 'Sector B - Compressor Rig-12', year: '2023', outcome: 'Minor gas leakage; manual shut-off valve isolated pipeline.', lessons: 'Increase inspection frequency of compression header joints.' },
  { name: 'Electrical Substation Arc Flash Case #02', score: '38%', location: 'Sector D - Transformer Sub-04', year: '2022', outcome: 'Breaker tripped on over-load; partial blackout resolved in 2h.', lessons: 'Calibrate relay delay coils regularly.' }
]

// Structured Knowledge Intelligence fallback data (Phase 5)
const FALLBACK_KNOWLEDGE_EXPLANATION = {
  'RSK-104': {
    summary: {
      risk_id: 'RSK-104',
      type: 'Thermal Runaway & Explosion Risk',
      severity: 'CRITICAL',
      confidence: '94.2%',
      zone: 'Zone C - Tank-04',
      equipment: 'TANK-04 (Reactor Core)',
      status: 'UNRESOLVED'
    },
    root_cause_chain: [
      { label: 'Ambient Gas Level Deviation (LEL > 10%)', desc: 'Gas concentration increasing' },
      { label: 'Ventilation Fan Tripped (FN-404)', desc: 'Forced ventilation offline' },
      { label: 'Hot Work Activity Logged (PTW-804)', desc: 'Maintenance welding active' },
      { label: 'Personnel presence detected (W-124)', desc: 'Safety operator inside thermal envelope' },
      { label: 'Catalyst Core Thermal Runaway spike (>130°C)', desc: 'Tank-04 reactor temp 142.4°C' }
    ],
    pattern_matcher: {
      current: [
        { key: 'Gas Concentration', val: '12.4 ppm (High)' },
        { key: 'Hot Work Permit', val: 'PTW-804 Active' },
        { key: 'Ventilation Fan', val: 'OFF (TRIPPED)' }
      ],
      historical_pattern: [
        { key: 'Gas Concentration', val: 'Gas level > 10 ppm' },
        { key: 'Hot Work Permit', val: 'Active in confined space' },
        { key: 'Ventilation Fan', val: 'Tripped / Defective' }
      ],
      similarity: '92%'
    },
    historical_incidents: [
      { 
        name: 'Visakhapatnam Steel Plant Gas Leak', 
        year: '2025', 
        similarity: '92%', 
        outcome: 'Explosion in scrubber pipeline. Severe facility rupture.', 
        lessons: 'Calibrate relay bypass valves and automate backup ventilation.',
        details: 'Gasket sealing degradation led to high pressure gas leak in core scrubber section during flange welding works.'
      },
      { 
        name: 'Plant B Near Miss incident', 
        year: '2024', 
        similarity: '54%', 
        outcome: 'Near-miss incident. Core isolated before runaway.', 
        lessons: 'Install high-vibration automatic trips on secondary shaft pumps.',
        details: 'Shaft misalignment led to compressor overheating while ventilation was switched to diagnostic standby mode.'
      }
    ],
    compliance: [
      { standard: 'OISD-STD-105 Clause 4.2.1', rule: 'Permit thermal envelope limits', status: 'FAIL', reason: 'Hot work permitted in active thermal alert envelope.' },
      { standard: 'OSHA 1910.119 PSM Limits', rule: 'Process Safety Management parameters', status: 'FAIL', reason: 'Vessel core pressure limits exceeded safety bounds.' },
      { standard: 'Fire Watch Deployment Code', rule: 'Mandatory fire watch coverage', status: 'FAIL', reason: 'Smartband coordinates indicate no dedicated watch worker inside Sector C.' },
      { standard: 'Emergency Fan Protocol', rule: 'Mechanical exhaust backup loops', status: 'PASS', reason: 'Auxiliary cooling fan backup line active.' }
    ],
    recommendations: [
      { action: 'Suspend Hot Work Permit PTW-804 immediately', priority: 1, reduction: '65%', time: '2 mins', status: 'AUTO-TRIGGERED' },
      { action: 'Enable Emergency Ventilation loops in Sector C', priority: 2, reduction: '45%', time: '1 min', status: 'EXECUTING' },
      { action: 'Evacuate Zone C gantry platforms', priority: 3, reduction: '92%', time: '5 mins', status: 'PENDING COMMANDER APPROVAL' },
      { action: 'Notify Incident Commander', priority: 4, reduction: '100%', time: 'Immediate', status: 'NOTIFICATION DISPATCHED' }
    ],
    supporting_documents: [
      { doc_id: 'OISD-105-PDF', title: 'OISD Permitting Regulations', type: 'STANDARD' },
      { doc_id: 'OSHA-1910.119', title: 'Process Safety Guideline', type: 'REGULATION' },
      { doc_id: 'SOP-SEC4-THERM', title: 'Reactor Thermal SOP Rev 4', type: 'INTERNAL_SOP' }
    ]
  },
  'RSK-202': {
    summary: {
      risk_id: 'RSK-202',
      type: 'Vibration Misalignment Threat',
      severity: 'WARNING',
      confidence: '88.4%',
      zone: 'Zone B - Rig-12',
      equipment: 'PUMP-06 (Hydraulic Pump)',
      status: 'UNRESOLVED'
    },
    root_cause_chain: [
      { label: 'Bearing Housing Temperature increase', desc: 'Bearing sensor 88.2°C' },
      { label: 'Pump shaft vibration displacement', desc: 'SCADA reads 7.8 mm/s' },
      { label: 'Smartband #124 proximity warning', desc: 'Worker within mechanical gantry limits' }
    ],
    pattern_matcher: {
      current: [
        { key: 'Bearing Temperature', val: '88.2°C (Warning)' },
        { key: 'Vibration displacement', val: '7.8 mm/s' }
      ],
      historical_pattern: [
        { key: 'Bearing Temperature', val: 'Bearing temp > 80°C' },
        { key: 'Vibration displacement', val: 'Vibration > 6.0 mm/s' }
      ],
      similarity: '78%'
    },
    historical_incidents: [
      { 
        name: 'Sector B Compressor Trip Event #02', 
        year: '2025', 
        similarity: '84%', 
        outcome: 'Compressor rotor damaged. Production pause for 48h.', 
        lessons: 'Perform monthly ultrasonic alignment scans on high load motors.',
        details: 'Grease lubricant degradation led to bearing seizure.'
      }
    ],
    compliance: [
      { standard: 'API 610 Rotor-dynamics', rule: 'Rotor displacement checks', status: 'FAIL', reason: 'Vibration registered 7.8 mm/s vs 6.0 mm/s limit.' },
      { standard: 'Smartband Proximity SOP', rule: 'Geofencing boundary warnings', status: 'FAIL', reason: 'Personnel logged inside restricted mechanical envelope.' }
    ],
    recommendations: [
      { action: 'Grease motor bearing housing', priority: 1, reduction: '40%', time: '10 mins', status: 'PENDING APPROVAL' },
      { action: 'Schedule rotor alignment sweep', priority: 2, reduction: '70%', time: 'Next Shift', status: 'SCHEDULED' }
    ],
    supporting_documents: [
      { doc_id: 'API-610-RDR', title: 'API 610 Centrifugal Pumps', type: 'STANDARD' },
      { doc_id: 'SOP-SEC8-VIBE', title: 'Vibration Diagnostics SOP', type: 'INTERNAL_SOP' }
    ]
  }
}


// Structured AI Copilot explanations database (Phase 5)
const FALLBACK_COPILOT_DATA = {
  'RSK-104': {
    situation: 'Reactor Tank-04 core thermal readings registered 142.4°C, exceeding safety baseline limits by +12.4°C. System pressure is building up at 1.4 bar/min.',
    whyMatters: 'Coexistence of active permit #804 (Hot Work welding) in Zone C with reactor temperature exceeding critical thresholds. This increases structural gas explosion risk dramatically.',
    evidence: [
      { label: 'Thermal Sensor SNSR-T104 Alert', checked: true },
      { label: 'Pressure Sensor SNSR-P104 Limit Breach', checked: true },
      { label: 'Active Hot Work permit #804', checked: true },
      { label: 'Personnel presence smartband #124', checked: true },
      { label: 'Emergency Fan FN-404 Offline', checked: false }
    ],
    history: [
      { name: 'Visakhapatnam Steel Plant Gas Leak (2025)', similarity: '92%', outcome: 'Explosion in pipeline; severe damage.', lessons: 'Automate cooling bypass valves.' },
      { name: 'Near Miss Plant B incident (2024)', similarity: '61%', outcome: 'Core cooled before runaway.', lessons: 'Vibration alignment sweeps monthly.' }
    ],
    compliance: [
      { standard: 'OSHA 1910.119 PSM Limits', rule: 'Process Safety boundaries', status: 'FAIL', reason: 'Vessel core pressure limits exceeded safety bounds.' },
      { standard: 'OISD Fire Watch Deployment Code', rule: 'Mandatory fire watch coverage', status: 'FAIL', reason: 'Smartband coordinates indicate no dedicated watch worker inside Sector C.' },
      { standard: 'Internal Safety SOP Section 4', rule: 'Bypass ventilation loop checks', status: 'PASS', reason: 'Auxiliary cooling fan backup line active.' }
    ],
    actions: [
      { action: 'Suspend Hot Work Permit PTW-804', priority: 'CRITICAL', effectiveness: 'High (65% Red)', time: '2 mins', status: 'AUTO-TRIGGERED' },
      { action: 'Enable Emergency Ventilation loops in Sector C', priority: 'HIGH', effectiveness: 'Medium (45% Red)', time: '1 min', status: 'EXECUTING' },
      { action: 'Evacuate Zone C gantry platforms', priority: 'HIGH', effectiveness: 'High (92% Red)', time: '5 mins', status: 'PENDING' },
      { action: 'Notify Incident Commander', priority: 'MEDIUM', effectiveness: 'Total (100% Red)', time: 'Immediate', status: 'DISPATCHED' }
    ],
    outcome: {
      without: 'Explosion probability continues increasing; potential structural core failure in 12 minutes.',
      with: 'Risk coefficient expected to drop below warning limits within 6 minutes after bypass activation.'
    },
    gauges: { aiConfidence: '94.2%', predictionConfidence: '96.1%', evidenceCompleteness: '80%', complianceCoverage: '75%' },
    stage: 6
  },
  'PUMP-06': {
    situation: 'Hydraulic Pumping Node displacement vibration registered 7.8 mm/s against warning limit of 6.0 mm/s. Bearing temperature holds at 88.2°C.',
    whyMatters: 'Rotor displacement triggers mechanical friction fatigue, which could lead to bearing seizure and total compression valve header failure.',
    evidence: [
      { label: 'Vibration displacement sensor SNSR-V120', checked: true },
      { label: 'Bearing temperature thermal SNSR-T202', checked: true },
      { label: 'Rotor-dynamics api-610 calibration', checked: true }
    ],
    history: [
      { name: 'Sector B Compressor Trip Event #02 (2025)', similarity: '84%', outcome: 'Rotor damaged; production paused for 48 hours.', lessons: 'Lubricate bearing housings.' }
    ],
    compliance: [
      { standard: 'API 610 rotor displacement', rule: 'Centrifugal pump boundaries', status: 'FAIL', reason: 'Vibration registered 7.8 mm/s vs 6.0 mm/s limit.' },
      { standard: 'Smartband Proximity SOP', rule: 'Geofencing boundary checks', status: 'PASS', reason: 'Personnel logged outside restricted mechanical envelope.' }
    ],
    actions: [
      { action: 'Apply grease lubricant to motor housing', priority: 'HIGH', effectiveness: 'Medium (40% Red)', time: '10 mins', status: 'APPROVED' },
      { action: 'Schedule shaft alignment calibration', priority: 'MEDIUM', effectiveness: 'High (70% Red)', time: 'Next Shift', status: 'SCHEDULED' }
    ],
    outcome: {
      without: 'Bearing temperature spikes past 110°C leading to rotor seizure within 4 hours.',
      with: 'Vibration displacement drops to 1.8 mm/s, extending service life by 18,000 hours.'
    },
    gauges: { aiConfidence: '88.4%', predictionConfidence: '91.2%', evidenceCompleteness: '99%', complianceCoverage: '90%' },
    stage: 4
  }
}

const DEFAULT_COPILOT_DATA = {
  situation: 'SCADA telemetry channels reporting nominal. Continuous background pattern matching active.',
  whyMatters: 'No active safety threats or compliance violations detected in selected coordinate zone.',
  evidence: [
    { label: 'All sensor feeds synchronized', checked: true },
    { label: 'PPE compliance check active', checked: true },
    { label: 'Permit logs verified', checked: true }
  ],
  history: [
    { name: 'OISD Core Overheat Case #14 (2024)', similarity: '12%', outcome: 'Nominal operation.', lessons: 'Routine calibration.' }
  ],
  compliance: [
    { standard: 'OSHA Safety Standards', rule: 'General facility compliance', status: 'PASS', reason: 'All active permits and safety checks hold nominal status.' }
  ],
  actions: [
    { action: 'Log telemetry cycle heartbeat check', priority: 'LOW', effectiveness: 'None', time: 'Ongoing', status: 'COMPLETED' }
  ],
  outcome: {
    without: 'Facility risk index maintains stable baseline at 1.41%.',
    with: 'N/A'
  },
  gauges: { aiConfidence: '99.2%', predictionConfidence: '99.4%', evidenceCompleteness: '100%', complianceCoverage: '100%' },
  stage: 7
};


export default function MissionControl() {
  const setView = useStore((state) => state.setView)
  const setProgressState = useStore((state) => state.setProgress)
  const activeTab = useStore((state) => state.activeTab)
  const setActiveTab = useStore((state) => state.setActiveTab)
  const setSelectedEquipment = useStore((state) => state.setSelectedEquipment)
  const selectedContext = useStore((state) => state.selectedContext)
  const setSelectedContext = useStore((state) => state.setSelectedContext)
  
  const user = useStore((state) => state.user)
  const logoutUser = useStore((state) => state.logoutUser)
  const [profileDropdownOpen, setProfileDropdownOpen] = useState(false)
  const [expandedIncidents, setExpandedIncidents] = useState({})

  // Resolve navigation items depending on role permissions (Phase 5)
  const navItems = useMemo(() => {
    if (!user) return [];
    const role = user.role;
    
    const allItems = [
      { id: 'overview', label: 'Overview', icon: <Compass size={14} /> },
      { id: 'twin', label: 'Digital Twin', icon: <Layers size={14} /> },
      { id: 'sensors', label: 'Sensor Network', icon: <Database size={14} /> },
      { id: 'predictions', label: 'Safety Intelligence', icon: <Shield size={14} /> },
      { id: 'timeline', label: 'Risk Timeline', icon: <Clock size={14} /> },
      { id: 'heatmap', label: 'Thermal Heatmap', icon: <Thermometer size={14} /> },
      { id: 'investigate', label: 'Incident Investigation', icon: <Shield size={14} /> },
      { id: 'response', label: 'Response Center', icon: <Shield size={14} /> },
      { id: 'recovery', label: 'Recovery Center', icon: <Shield size={14} /> },
      { id: 'assets', label: 'Asset Health Center', icon: <Shield size={14} /> },
      { id: 'reports', label: 'Reports & Analytics', icon: <FileText size={14} /> },
      { id: 'admin', label: 'Administration', icon: <Settings size={14} /> }
    ];

    if (role === 'Administrator') return allItems;
    if (role === 'Safety Officer') {
      return allItems.filter(item => ['predictions', 'investigate', 'response', 'recovery', 'reports'].includes(item.id));
    }
    if (role === 'Maintenance Engineer') {
      return allItems.filter(item => ['twin', 'assets', 'reports'].includes(item.id));
    }
    if (role === 'Executive') {
      return allItems.filter(item => ['overview', 'predictions', 'timeline', 'heatmap', 'reports'].includes(item.id));
    }
    if (role === 'Control Room Operator' || role === 'Operator') {
      return allItems.filter(item => ['overview', 'twin', 'response', 'reports'].includes(item.id));
    }
    return [];
  }, [user]);

  // Keep activeTab aligned to permitted role navigation items
  useEffect(() => {
    if (navItems.length > 0 && !navItems.some(item => item.id === activeTab)) {
      setActiveTab(navItems[0].id);
    }
  }, [navItems, activeTab, setActiveTab]);

  // Memoize Copilot Decision Assistance context updates (Phase 5)
  const copilotData = useMemo(() => {
    if (!selectedContext || !selectedContext.id) return DEFAULT_COPILOT_DATA;
    const id = String(selectedContext.id).toUpperCase();
    if (id.includes('TANK-04') || id.includes('104') || id.includes('ZONE C') || id.includes('VALVE-12') || id.includes('804') || id.includes('W-124') || id.includes('RSK-104')) {
      return FALLBACK_COPILOT_DATA['RSK-104'];
    }
    if (id.includes('PUMP-06') || id.includes('NODE-06') || id.includes('V120') || id.includes('T202') || id.includes('202') || id.includes('ZONE B') || id.includes('W-106') || id.includes('RSK-202')) {
      return FALLBACK_COPILOT_DATA['PUMP-06'];
    }
    return DEFAULT_COPILOT_DATA;
  }, [selectedContext]);


  // Integration & Unified Context States
  const [backendStatus, setBackendStatus] = useState('Probing...')
  const [loading, setLoading] = useState(true)

  // Telemetry metadata (Backend Awareness)
  const [telemetryMeta, setTelemetryMeta] = useState({
    inferenceLatency: '12ms',
    modelBranch: 'ResNet-Argus-v2.9',
    graphSyncTime: '4ms',
    eventIngestDelay: '2ms',
    kafkaStatus: 'NOMINAL',
    redisCacheStatus: 'ACTIVE'
  })

  const [dashboardStats, setDashboardStats] = useState({
    totalSensors: 14957,
    offlineChannels: 0,
    predictionAccuracy: 99.24,
    riskScore: 1.41,
    oshaCompliance: 99.98,
    activePermits: 14,
    incidentsToday: 0,
    mitigationStatus: 'AUTOMATED',
    connectedWorkers: 14
  })

  const [alerts, setAlerts] = useState([
    { id: 'RSK-104', title: 'Thermal Deviation in Zone C', desc: 'Vessel Tank-04 thermal readings outside standard nominal range (exceeded +12°C). AI Rerouted.', status: 'CRITICAL', ack: false },
    { id: 'RSK-202', title: 'Proximity Warning in Zone B', desc: 'Personnel wearing smart band #124 detected within 1.5m zone of active mechanical rig #12.', status: 'WARNING', ack: false }
  ])

  const [twinHierarchy, setTwinHierarchy] = useState(FALLBACK_HIERARCHY)
  const [sensors, setSensors] = useState(FALLBACK_SENSORS)
  const [risks, setRisks] = useState(FALLBACK_RISKS)
  const [timelineEvents, setTimelineEvents] = useState(FALLBACK_TIMELINE)
  const [workers] = useState(FALLBACK_WORKERS)

  // Incident Replay states
  const [replayProgress, setReplayProgress] = useState(50) // 0 to 100
  const [isReplayPlaying, setIsReplayPlaying] = useState(false)
  const [selectedHistIncident, setSelectedHistIncident] = useState(null)

  // UI Interactive States
  const [liveTime, setLiveTime] = useState(new Date())
  const [eventsProcessed, setEventsProcessed] = useState(1847204)
  const [search, setSearch] = useState('')
  const [sortCol, setSortCol] = useState(null)
  const [sortAsc, setSortAsc] = useState(true)
  const [statusFilter, setStatusFilter] = useState('ALL')
  const [heatmapMetric, setHeatmapMetric] = useState('temp')
  const [heatmapRefresh, setHeatmapRefresh] = useState(true)
  const [timelineFilter, setTimelineFilter] = useState('ALL')
  const [hoveredTimelineId, setHoveredTimelineId] = useState(null)
  const [copilotCollapsed, setCopilotCollapsed] = useState(true)


  const [syncLogs, setSyncLogs] = useState([
    { id: 1, text: '[SYNC] SCADA core telemetry stream synchronized in 4ms.', type: 'info' },
    { id: 2, text: '[AI] Remaining Useful Life (RUL) calculated for Tank-04: 180 hours remaining.', type: 'ai' },
    { id: 3, text: '[SENSOR] Thermal sensor SNSR-T104 value registered: 142.4°C.', type: 'warning' },
    { id: 4, text: '[OPERATOR] Operator acknowledged Tank-04 alert state.', type: 'success' }
  ])

  const [notifications, setNotifications] = useState([])

  // Response Orchestration Center States (Phase 5)
  const [responseIncident, setResponseIncident] = useState({
    id: 'INC-2026-104',
    severity: 'CRITICAL',
    status: 'UNDER RESPONSE',
    zone: 'Zone C - Tank-04',
    equipment: 'TANK-04 (Thermal Reactor)',
    detectionTime: '08:24:02 UTC',
    timeSince: '7 mins',
    riskScore: '94.2%',
    escalationProb: '82.5%',
    commander: 'Commander S. Kumar',
    plan: 'Reactor Thermal Runaway Protocol B-4'
  })

  const [responsePlaybook, setResponsePlaybook] = useState([
    { label: 'Incident Detected', status: 'Completed', time: '08:24:02' },
    { label: 'Supervisor Notified', status: 'Completed', time: '08:24:10' },
    { label: 'Stop Pump (PUMP-01)', status: 'Completed', time: '08:24:18' },
    { label: 'Close Isolation Valve (VALVE-01)', status: 'Running', time: '08:24:35' },
    { label: 'Activate Fire Suppression', status: 'Pending', time: '' },
    { label: 'Shutdown Electrical Feed', status: 'Pending', time: '' },
    { label: 'Evacuate Workers (R. Madhu)', status: 'Pending', time: '' },
    { label: 'Isolate Zone C boundaries', status: 'Pending', time: '' },
    { label: 'Verify Gas Levels (LEL normal)', status: 'Pending', time: '' },
    { label: 'Restart Safe Operations', status: 'Pending', time: '' }
  ])

  const [responseTeams] = useState([
    { team: 'Fire Suppression Group', leader: 'L. Patel', status: 'Responding', task: 'Deploy foam barrier above reactor deck', eta: '3 mins', comm: 'Active (Ch. 3)', zone: 'Zone C' },
    { team: 'Maintenance Dispatch', leader: 'J. Doe', status: 'En Route', task: 'Diagnose Valve-12 actuator diaphragm leakage', eta: '5 mins', comm: 'Active (Ch. 1)', zone: 'Zone C' },
    { team: 'Medical Emergency Team', leader: 'Dr. Mehta', status: 'Available', task: 'Standing by at Sector D muster station', eta: 'Standing By', comm: 'Standby (Ch. 9)', zone: 'Zone D' },
    { team: 'Electrical Isolation Team', leader: 'R. Shah', status: 'Assigned', task: 'Arm main breaker isolation line #14', eta: 'Immediate', comm: 'Active (Ch. 5)', zone: 'Zone B' }
  ])

  const [responseTimeline, setResponseTimeline] = useState([
    { time: '08:31:12', type: 'SUPPRESSION', message: 'Foam suppressor valves armed on deck level.' },
    { time: '08:30:18', type: 'VALVE', message: 'Valve V-09 successfully isolated Catalyst core.' },
    { time: '08:30:10', type: 'NOTIFICATION', message: 'Supervisor commander dispatched active warning alert.' },
    { time: '08:24:04', type: 'AI ENGINE', message: 'AI Engine generated compound threat risk RSK-104.' },
    { time: '08:24:02', type: 'SCADA', message: 'Critical gas temperature exceeded threshold limit (+12.4°C).' }
  ])

  // Recovery Management Center States (Phase 5)
  const [recoveryIncident, setRecoveryIncident] = useState({
    id: 'REC-2026-104',
    incidentRef: 'INC-2026-104',
    progress: 45,
    phase: 'Equipment Inspection',
    downtime: '42 mins',
    estRemaining: '1h 15m',
    lead: 'Lead Engineer A. Roy',
    priority: 'HIGH',
    readiness: 78
  })

  const [recoveryChecklist, setRecoveryChecklist] = useState([
    { label: 'Incident Contained', status: 'Completed' },
    { label: 'Equipment Shutdown Verified', status: 'Completed' },
    { label: 'Gas Levels Safe', status: 'Completed' },
    { label: 'Pressure Stable', status: 'Completed' },
    { label: 'Electrical Isolation Removed', status: 'Running' },
    { label: 'Mechanical Inspection Complete', status: 'Pending' },
    { label: 'Safety Officer Approval', status: 'Pending' },
    { label: 'Supervisor Approval', status: 'Pending' },
    { label: 'Operations Approval', status: 'Pending' },
    { label: 'Restart Equipment', status: 'Pending' },
    { label: 'Resume Production', status: 'Pending' }
  ])

  const [recoveryEquipment, setRecoveryEquipment] = useState([
    { asset: 'TANK-04', opStatus: 'Offline', inspectStatus: 'In Progress', maintRequired: 'Thermal sensor calibration', estRestart: '45 mins', health: '21%', lastInspect: '08:15', engineer: 'M. Vance' },
    { asset: 'PUMP-06', opStatus: 'Nominal', inspectStatus: 'Complete', maintRequired: 'Shaft realignment validation', estRestart: 'Restored', health: '98%', lastInspect: '08:22', engineer: 'P. Kent' },
    { asset: 'Valve V-09', opStatus: 'Restricted', inspectStatus: 'Complete', maintRequired: 'None', estRestart: 'Restored', health: '100%', lastInspect: '08:10', engineer: 'M. Vance' },
    { asset: 'Compressor C-12', opStatus: 'Nominal', inspectStatus: 'Complete', maintRequired: 'Filter swap', estRestart: 'Restored', health: '97%', lastInspect: '08:00', engineer: 'P. Kent' }
  ])

  const [recoveryTimeline, setRecoveryTimeline] = useState([
    { time: '13:30', type: 'INSPECTION', message: 'Mechanical inspect team deployed to deck.' },
    { time: '13:20', type: 'GAS NORMAL', message: 'LEL gas concentration registers nominal levels (0.01% LEL).' },
    { time: '13:16', type: 'ISOLATED', message: 'Reactor Tank-04 electrical isolations armed.' },
    { time: '13:10', type: 'CONTAINMENT', message: 'Thermal runaway peak contained via cooling bypass lines.' }
  ])

  const [recoveryLessons] = useState({
    cause: 'Pre-heater catalyst temperature runaway due to minor valve actuators leakage.',
    factors: 'Hot work welding permit active within Zone C during temperature surge, with auxiliary warning fan loops offline.',
    actions: 'Bypass ventilation loop armed; prompt personnel geofence evacuation.',
    opportunities: 'Automate high pressure safety shut-down valves trigger to bypass state.',
    sopUpdates: 'OSHA PSM limits check interval shifted from quarterly to monthly.',
    training: 'Run simulated heat stress response drills for control room crew quarterly.',
    riskReduction: '85% risk reduction target estimated.'
  })

  // Asset Health Intelligence States & useMemo Hooks (Phase 5)
  const [assetHealthFleet] = useState({
    total: 148,
    healthy: 136,
    warning: 8,
    critical: 4,
    avgHealth: 92,
    avgRul: 240,
    maintDue: 2,
    activeOrders: 5
  })

  const [assetHealthExplorer] = useState([
    { id: 'TANK-04', name: 'Thermal Reactor Vessel', status: 'CRITICAL', health: 21, rul: 8, criticality: 'HIGH', hours: 14820, lastMaint: '2026-05-10', nextMaint: '2026-07-20' },
    { id: 'PUMP-06', name: 'Rig-12 Hydraulic Pump', status: 'WARNING', health: 74, rul: 5, criticality: 'HIGH', hours: 8430, lastMaint: '2026-06-15', nextMaint: '2026-07-18' },
    { id: 'VALVE-09', name: 'Coolant Flow Bypass Valve', status: 'NOMINAL', health: 98, rul: 180, criticality: 'MEDIUM', hours: 4320, lastMaint: '2026-04-12', nextMaint: '2026-10-12' },
    { id: 'COMP-12', name: 'Sector C Main Compressor', status: 'NOMINAL', health: 96, rul: 210, criticality: 'MEDIUM', hours: 12100, lastMaint: '2026-05-18', nextMaint: '2026-11-18' },
    { id: 'HX-02', name: 'Feed Heat Exchanger', status: 'NOMINAL', health: 94, rul: 150, criticality: 'HIGH', hours: 6720, lastMaint: '2026-03-24', nextMaint: '2026-09-24' },
    { id: 'MOTOR-14', name: 'Reactor Stirrer Motor', status: 'NOMINAL', health: 90, rul: 120, criticality: 'HIGH', hours: 9800, lastMaint: '2026-06-01', nextMaint: '2026-12-01' }
  ])

  const [selectedAssetId, setSelectedAssetId] = useState('PUMP-06')
  const [assetFilter, setAssetFilter] = useState('ALL')
  const [reportTimeFilter, setReportTimeFilter] = useState('7d')
  const [reportPlantFilter, setReportPlantFilter] = useState('CO-LOC_04')
  const [reportZoneFilter, setReportZoneFilter] = useState('ALL')
  const [reportRiskFilter, setReportRiskFilter] = useState('ALL')

  // Administration Center States (Phase 5)
  const [adminUsers] = useState([
    { id: 'USR-01', name: 'R. Madhu', role: 'Administrator', shift: 'Alpha (Morning)', status: 'Online', lastActive: 'Just Now', plant: 'CO-LOC_04', permissions: 'Full System Control & Root Admin' },
    { id: 'USR-02', name: 'K. Kaushik', role: 'Plant Manager', shift: 'Alpha (Morning)', status: 'Online', lastActive: '2 mins ago', plant: 'CO-LOC_04', permissions: 'Plant Operations, Permits & Reports' },
    { id: 'USR-03', name: 'S. Vance', role: 'Safety Officer', shift: 'Bravo (Evening)', status: 'Online', lastActive: '5 mins ago', plant: 'CO-LOC_04', permissions: 'Safety Intelligence, Response & Recovery' },
    { id: 'USR-04', name: 'P. Kent', role: 'Maintenance Engineer', shift: 'Alpha (Morning)', status: 'Online', lastActive: '12 mins ago', plant: 'CO-LOC_04', permissions: 'Asset Health, Work Orders & Calibrations' },
    { id: 'USR-05', name: 'A. Thorne', role: 'Control Room Operator', shift: 'Charlie (Night)', status: 'Offline', lastActive: '4 hours ago', plant: 'CO-LOC_04', permissions: 'SCADA Monitoring, Alarms & Control' },
    { id: 'USR-06', name: 'E. Mercer', role: 'Supervisor', shift: 'Alpha (Morning)', status: 'Online', lastActive: '1 min ago', plant: 'CO-LOC_04', permissions: 'Shift Oversight, Approvals & Logs' }
  ])

  const [adminConfigs, setAdminConfigs] = useState([
    { key: 'scada_polling', label: 'SCADA Polling Interval', val: '500 ms', defaultVal: '1000 ms', modified: '10 mins ago', by: 'R. Madhu' },
    { key: 'telemetry_buffer', label: 'Telemetry Buffer Size', val: '10,000 events', defaultVal: '5,000 events', modified: '1 hour ago', by: 'R. Madhu' },
    { key: 'predict_threshold', label: 'Prediction Threshold', val: '85 %', defaultVal: '80 %', modified: '2 days ago', by: 'S. Vance' },
    { key: 'critical_alert', label: 'Critical Alert Threshold', val: '90 %', defaultVal: '90 %', modified: '5 days ago', by: 'System Auto' },
    { key: 'notif_timeout', label: 'Notification Timeout', val: '30 s', defaultVal: '60 s', modified: 'Yesterday', by: 'R. Madhu' },
    { key: 'twin_refresh', label: 'Digital Twin Refresh Interval', val: '100 ms', defaultVal: '250 ms', modified: '3 hours ago', by: 'R. Madhu' },
    { key: 'risk_confidence', label: 'Risk Confidence Threshold', val: '92 %', defaultVal: '90 %', modified: '4 days ago', by: 'S. Vance' }
  ])

  const [adminModels] = useState([
    { name: 'Risk Prediction Engine', version: 'v2.9.4', accuracy: '99.2%', deployed: '2026-06-15', latency: '12 ms', gpu: '42%', status: 'DEPLOYED' },
    { name: 'Anomaly Detection Engine', version: 'v3.1.0', accuracy: '98.7%', deployed: '2026-07-01', latency: '8 ms', gpu: '31%', status: 'DEPLOYED' },
    { name: 'Remaining Useful Life (RUL)', version: 'v1.8.2', accuracy: '96.4%', deployed: '2026-05-20', latency: '15 ms', gpu: '54%', status: 'DEPLOYED' },
    { name: 'Knowledge Intelligence Graph', version: 'v4.0.1', accuracy: '99.8%', deployed: '2026-07-10', latency: '4 ms', gpu: '18%', status: 'DEPLOYED' },
    { name: 'AI Safety Copilot', version: 'v2.2.0', accuracy: '99.1%', deployed: '2026-07-12', latency: '10 ms', gpu: '38%', status: 'DEPLOYED' }
  ])

  const [adminServices] = useState([
    { name: 'FastAPI Core Service', status: 'ONLINE', latency: '4 ms', health: 100, uptime: '99.99%' },
    { name: 'Redis Cache Cluster', status: 'ONLINE', latency: '1 ms', health: 100, uptime: '100%' },
    { name: 'PostgreSQL Primary DB', status: 'ONLINE', latency: '3 ms', health: 99.9, uptime: '99.98%' },
    { name: 'Apache Kafka Event Bus', status: 'ONLINE', latency: '2 ms', health: 100, uptime: '99.99%' },
    { name: 'Neo4j Graph Database', status: 'ONLINE', latency: '6 ms', health: 99.8, uptime: '99.95%' },
    { name: 'Object Storage (S3/MinIO)', status: 'ONLINE', latency: '8 ms', health: 100, uptime: '99.99%' },
    { name: 'WebSocket Telemetry Server', status: 'ONLINE', latency: '2 ms', health: 100, uptime: '100%' }
  ])

  const [adminAudits] = useState([
    { id: 'AUD-901', user: 'R. Madhu', action: 'Configuration Change', detail: 'Updated SCADA Polling Interval to 500ms', timestamp: '11:02:14' },
    { id: 'AUD-902', user: 'S. Vance', action: 'Alarm Acknowledged', detail: 'Acknowledged Risk RSK-104 on Tank-04', timestamp: '10:45:30' },
    { id: 'AUD-903', user: 'R. Madhu', action: 'Model Deployment', detail: 'Deployed AI Safety Copilot v2.2.0 to Cluster', timestamp: '09:15:00' },
    { id: 'AUD-904', user: 'K. Kaushik', action: 'Report Export', detail: 'Exported Executive Safety Summary PDF', timestamp: '08:30:12' },
    { id: 'AUD-905', user: 'System', action: 'Emergency Shutdown', detail: 'Triggered Valve-12 auto-isolation sequence', timestamp: '07:12:45' },
    { id: 'AUD-906', user: 'P. Kent', action: 'Recovery Approval', detail: 'Approved Mechanical Inspection for Pump-06', timestamp: '06:50:22' },
    { id: 'AUD-907', user: 'A. Thorne', action: 'User Login', detail: 'Operator session started from Terminal #04', timestamp: '06:00:00' }
  ])

  const [auditUserFilter, setAuditUserFilter] = useState('ALL')
  const [auditActionFilter, setAuditActionFilter] = useState('ALL')

  useEffect(() => {
    if (activeTab === 'admin') {
      apiService.getAdminUsers().catch(() => {})
      apiService.getAdminConfig().catch(() => {})
      apiService.getAdminModels().catch(() => {})
      apiService.getAdminServices().catch(() => {})
      apiService.getAdminAudits().catch(() => {})
    }
  }, [activeTab])

  // Final Phase Polish: Command Palette, Notifications & Live Demo Mode
  const [commandPaletteOpen, setCommandPaletteOpen] = useState(false)
  const [commandSearchQuery, setCommandSearchQuery] = useState('')
  const [notificationCenterOpen, setNotificationCenterOpen] = useState(false)
  const [notificationFilter, setNotificationFilter] = useState('ALL')
  const [notificationsList, setNotificationsList] = useState([
    { id: 'NOTIF-01', type: 'CRITICAL', title: 'Thermal Excursion Risk', time: 'Just Now', read: false, desc: 'Tank-04 temperature registered 142.4°C exceeding safety limit.' },
    { id: 'NOTIF-02', type: 'WARNING', title: 'Vibration Displacement Warning', time: '10m ago', read: false, desc: 'Pump-06 bearing displacement registered 7.8 mm/s.' },
    { id: 'NOTIF-03', type: 'SYSTEM', title: 'AI Copilot Model Updated', time: '1h ago', read: true, desc: 'Safety Copilot v2.2.0 deployed to inference node cluster.' },
    { id: 'NOTIF-04', type: 'MAINTENANCE', title: 'Work Order WO-8902 Created', time: '2h ago', read: true, desc: 'Corrective maintenance work order assigned to P. Kent.' }
  ])

  // Ctrl + K / Cmd + K Keydown Listener for Command Palette
  useEffect(() => {
    const handleKeyDown = (e) => {
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') {
        e.preventDefault()
        setCommandPaletteOpen((prev) => !prev)
      } else if (e.key === 'Escape') {
        setCommandPaletteOpen(false)
        setNotificationCenterOpen(false)
      }
    }
    window.addEventListener('keydown', handleKeyDown)
    return () => window.removeEventListener('keydown', handleKeyDown)
  }, [])

  // Realistic Demo Simulation Loop: updates telemetry slightly if backend is cached/offline
  useEffect(() => {
    const simTimer = setInterval(() => {
      // Micro fluctuation in temperature sensor value
      setSensors((prev) =>
        prev.map((s) => {
          if (s.id === 'SNSR-T104') {
            const jitter = (Math.random() - 0.5) * 0.4
            const newVal = +(s.val + jitter).toFixed(1)
            return { ...s, val: newVal }
          }
          return s
        })
      )
      setEventsProcessed((prev) => prev + Math.floor(Math.random() * 3) + 1)
    }, 3000)

    return () => clearInterval(simTimer)
  }, [])

  const assetPrediction = useMemo(() => {
    if (selectedAssetId === 'TANK-04') {
      return {
        asset: 'TANK-04',
        anomaly: 'Thermal runaway trajectory / Wall stress warning',
        probability: 92,
        rul: '8 Days',
        confidence: 94,
        action: 'Relieve catalyst vessel pressure and run ultrasonic wall test',
        cause: 'Localized catalyst core temperature spike exceeding PSM parameters',
        downtime: '36 hours',
        cost: '$45,000',
        reduction: '96%'
      };
    }
    return {
      asset: 'PUMP-06',
      anomaly: 'High vibration displacement / Bearing cage wear',
      probability: 82,
      rul: '5 Days',
      confidence: 96,
      action: 'Replace Outboard Bearing Assembly & Re-align Shaft',
      cause: 'Mechanical shaft misalignment causing transient vibration anomalies',
      downtime: '4 hours',
      cost: '$3,200',
      reduction: '85%'
    };
  }, [selectedAssetId])

  const assetPlanningBoard = useMemo(() => {
    if (selectedAssetId === 'TANK-04') {
      return [
        { wo: 'WO-9840', priority: 'CRITICAL', engineer: 'M. Vance', type: 'Corrective', duration: '24 hrs', parts: 'Catalyst Core Gaskets', approval: 'APPROVED', progress: 45 },
        { wo: 'WO-9842', priority: 'HIGH', engineer: 'P. Kent', type: 'Predictive', duration: '12 hrs', parts: 'Thermal sensor array', approval: 'PENDING', progress: 0 }
      ];
    }
    return [
      { wo: 'WO-8430', priority: 'HIGH', engineer: 'P. Kent', type: 'Predictive', duration: '4 hrs', parts: 'SKF Bearing Kit, Spacer', approval: 'APPROVED', progress: 20 },
      { wo: 'WO-8431', priority: 'MEDIUM', engineer: 'J. Doe', type: 'Preventive', duration: '2 hrs', parts: 'Lube Grease Type-H', approval: 'APPROVED', progress: 100 }
    ];
  }, [selectedAssetId])

  const assetLifecycleTimeline = useMemo(() => {
    if (selectedAssetId === 'TANK-04') {
      return [
        { time: '2026-05-10', type: 'MAINTENANCE', message: 'Pressure relief valve seal check completed.' },
        { time: '2025-10-15', type: 'SENSOR UPGRADE', message: 'Mounted digital fiberoptic thermowell.' },
        { time: '2024-06-01', type: 'COMMISSIONED', message: 'High pressure vessel certified for production.' },
        { time: '2024-04-12', type: 'INSTALLED', message: 'Reactor shell set on primary Sector C pad foundation.' }
      ];
    }
    return [
      { time: '2026-06-15', type: 'MAINTENANCE', message: 'Shaft coupling visual audit completed.' },
      { time: '2026-02-10', type: 'BEARING REPLACEMENT', message: 'Inboard bearing swap completed.' },
      { time: '2025-08-20', type: 'MOTOR ALIGNMENT', message: 'Rotor laser alignment correction task finished.' },
      { time: '2024-12-05', type: 'INSTALLED', message: 'Rig-12 feed pump installed on main skid.' }
    ];
  }, [selectedAssetId])

  // Helper to trigger subtle toast notifications
  const showNotification = (title, message, severity) => {
    const id = Date.now();
    setNotifications(prev => [...prev, { id, title, message, severity }]);
    
    // Auto remove after 4.5 seconds
    setTimeout(() => {
      setNotifications(prev => prev.filter(n => n.id !== id));
    }, 4500);
  }

  // Subscribe to real-time events from streamingService
  useEffect(() => {
    streamingService.connect();

    const unsubscribe = streamingService.subscribe((evt) => {
      // 1. Status Bar Latencies / Rate Updates
      setTelemetryMeta(prev => ({
        ...prev,
        graphSyncTime: `${streamingService.metrics.latencyMs}ms`,
        inferenceLatency: `${streamingService.metrics.latencyMs + 5}ms`,
        lastEventTime: streamingService.metrics.lastEventTime
      }));

      // 2. Sensor reading modifications
      if (evt.type === 'SensorUpdated') {
        setSensors(prev => prev.map(s => s.id === evt.id ? { ...s, val: evt.val, trend: evt.trend, status: evt.status } : s));

        // Sync detail inspectors
        if (selectedContext && selectedContext.type === 'sensor' && selectedContext.id === evt.id) {
          setSelectedContext(prev => ({
            ...prev,
            data: { ...prev.data, val: evt.val, trend: evt.trend, status: evt.status }
          }));
        }

        // Raise warning notification if critical threshold crossed
        if (evt.status === 'CRITICAL' && Math.random() > 0.8) {
          showNotification('SCADA Telemetry Alarm', `${evt.id} reached threshold: ${evt.val}°C in reactor core.`, 'critical');
        }
      }

      // 3. Worker Movement tracking
      if (evt.type === 'WorkerMoved') {
        // Sync inspectors
        if (selectedContext && selectedContext.type === 'worker' && selectedContext.id === evt.id) {
          setSelectedContext(prev => ({
            ...prev,
            data: { ...prev.data, zone: evt.zone, tasks: evt.tasks }
          }));
        }
        
        if (Math.random() > 0.85) {
          showNotification('Worker Location Sync', `${evt.name} detected near ${evt.zone}.`, 'nominal');
        }
      }

      // 4. Live Risk calculations
      if (evt.type === 'RiskUpdated') {
        setRisks(prev => prev.map(r => r.id === evt.id ? { ...r, confidence: evt.confidence } : r));

        if (selectedContext && selectedContext.type === 'risk' && selectedContext.id === evt.id) {
          setSelectedContext(prev => ({
            ...prev,
            data: { ...prev.data, confidence: evt.confidence }
          }));
        }
      }

      // 5. Dynamic timeline entries (smooth prepended live feed)
      if (evt.type === 'TimelineEvent') {
        setTimelineEvents(prev => [evt, ...prev]);

        if (evt.risk === 'WARNING' || evt.risk === 'CRITICAL') {
          showNotification('AI Risk Prediction', evt.title, evt.risk === 'CRITICAL' ? 'critical' : 'warning');
        }
      }

      // 6. Executive KPI aggregates updates
      if (evt.type === 'KPIUpdated') {
        setDashboardStats(prev => ({
          ...prev,
          riskScore: evt.riskScore,
          predictionAccuracy: evt.predictionAccuracy
        }));
      }
    });

    return () => {
      unsubscribe();
      streamingService.disconnect();
    }
  }, [selectedContext, setSelectedContext]);

  // Ingestion: Fetch data on mount
  useEffect(() => {
    let active = true;

    const queryBackendData = async () => {
      try {
        await apiService.getHealth();
        if (!active) return;

        const [summary, twin, rawRisks, rawEvents] = await Promise.all([
          apiService.getExecutiveSummary().catch(() => null),
          apiService.getDigitalTwinRoot().catch(() => null),
          apiService.getActiveRisks().catch(() => null),
          apiService.getEvents({ limit: 50 }).catch(() => null)
        ]);

        if (!active) return;
        setBackendStatus('Connected');

        // Map telemetry latency stats
        if (summary && summary.system_health) {
          const sys = summary.system_health;
          setTelemetryMeta({
            inferenceLatency: `${sys.buses?.RiskBus?.latency_ms || 12}ms`,
            modelBranch: 'ResNet-Argus-v2.9',
            graphSyncTime: `${sys.buses?.EventBus?.latency_ms || 4}ms`,
            eventIngestDelay: '2ms',
            kafkaStatus: sys.buses?.EventBus?.status || 'NOMINAL',
            redisCacheStatus: sys.redis || 'ACTIVE'
          });
        }

        // 1. Map dashboard summary
        if (summary) {
          const kpis = summary.kpis || {};
          const alertsList = summary.alerts || [];
          setDashboardStats(prev => ({
            ...prev,
            riskScore: kpis.overall_safety_score ? (100 - kpis.overall_safety_score).toFixed(2) : prev.riskScore,
            oshaCompliance: kpis.compliance_percentage || prev.oshaCompliance,
            predictionAccuracy: kpis.compliance_percentage || prev.predictionAccuracy
          }));

          if (alertsList.length > 0) {
            setAlerts(alertsList.map((a, i) => ({
              id: a.zone_id || i,
              title: `High Risk Hazard: ${a.zone_id}`,
              desc: `Active threat density at ${(a.risk_density * 100).toFixed(1)}% with ${a.active_hazards} active anomalies.`,
              status: a.risk_density > 0.7 ? 'CRITICAL' : 'WARNING',
              ack: false
            })));
          }
        }

        // 2. Map Digital Twin Projections
        if (twin) {
          setDashboardStats(prev => ({
            ...prev,
            totalSensors: twin.zones ? twin.zones.reduce((sum, z) => sum + (z.sensors ? z.sensors.length : 0), 0) : prev.totalSensors,
            activePermits: twin.total_active_permits || prev.activePermits,
            connectedWorkers: twin.total_workers_on_site || prev.connectedWorkers
          }));

          const tanks = [];
          const pumps = [];
          const pipelines = [];
          const valves = [];

          twin.zones.forEach(z => {
            if (z.machines) {
              z.machines.forEach(m => {
                const item = {
                  id: m.id,
                  name: m.name,
                  status: m.status.toUpperCase(),
                  temp: m.parameters?.temperature ? `${m.parameters.temperature}°C` : '42.8°C',
                  pressure: m.parameters?.pressure ? `${m.parameters.pressure} bar` : '2.1 bar',
                  vibration: m.parameters?.vibration ? `${m.parameters.vibration} mm/s` : '1.1 mm/s',
                  health: m.status === 'critical' ? 21 : m.status === 'warning' ? 68 : 99,
                  rul: '14,200 Hours',
                  risk: m.status === 'critical' ? '94.2%' : '0.1%',
                  last: '2026-07-15',
                  fail: m.status === 'critical' ? 'Structural integrity limits breached' : 'None',
                  recommendedAction: m.status === 'critical' ? 'Activate auxiliary depressurisation lines.' : 'None',
                  zone_id: z.id
                };

                if (m.name.toLowerCase().includes('tank')) tanks.push(item);
                else if (m.name.toLowerCase().includes('pump') || m.name.toLowerCase().includes('compressor')) pumps.push(item);
                else if (m.name.toLowerCase().includes('pipe')) pipelines.push(item);
                else valves.push(item);
              });
            }
          });

          if (tanks.length || pumps.length || pipelines.length || valves.length) {
            setTwinHierarchy({
              tanks: tanks.length ? tanks : FALLBACK_HIERARCHY.tanks,
              pumps: pumps.length ? pumps : FALLBACK_HIERARCHY.pumps,
              pipelines: pipelines.length ? pipelines : FALLBACK_HIERARCHY.pipelines,
              valves: valves.length ? valves : FALLBACK_HIERARCHY.valves
            });
          }

          // Build Live Sensor network table
          const sensorList = [];
          twin.zones.forEach(z => {
            if (z.sensors) {
              z.sensors.forEach(s => {
                sensorList.push({
                  id: s.id,
                  location: z.name,
                  type: s.sensor_type,
                  val: s.current_value !== null ? s.current_value : 0,
                  unit: s.unit || '',
                  status: s.status.toUpperCase(),
                  health: s.reading_quality === 'GOOD' ? 99 : 75,
                  trend: 'STABLE',
                  calib: 'VALIDATED (2026-07-01)',
                  parent: s.sensor_type === 'Thermal' ? 'TANK-04' : 'PUMP-06'
                });
              });
            }
          });

          if (sensorList.length > 0) {
            setSensors(sensorList);
          }
        }

        // 3. Map active risks
        if (rawRisks && rawRisks.length > 0) {
          const mappedRisks = rawRisks.map((r, i) => {
            const fallback = FALLBACK_RISKS[i] || FALLBACK_RISKS[0];
            return {
              id: r.id || `RSK-${100 + i}`,
              type: r.type || fallback.type,
              risk_level: r.risk_level || fallback.risk_level,
              confidence: r.confidence || fallback.confidence,
              zone_id: r.zone_id || fallback.zone_id,
              rule_name: r.rule_name || fallback.rule_name,
              root_cause: r.root_cause || fallback.root_cause,
              factors: r.factors || fallback.factors,
              similar_incidents: r.similar_incidents || fallback.similar_incidents,
              regulations: r.regulations || fallback.regulations,
              actions: r.actions || fallback.actions,
              evidence: r.evidence || fallback.evidence,
              pipeline_stage: r.pipeline_stage || fallback.pipeline_stage
            };
          });
          setRisks(mappedRisks);
          setSelectedContext({
            type: 'risk',
            id: mappedRisks[0].id,
            data: mappedRisks[0]
          });
        }

        // 4. Map Timeline Events
        if (rawEvents && rawEvents.data) {
          const eventsList = rawEvents.data.map(evt => ({
            id: evt.event_id,
            time: new Date(evt.timestamp).toLocaleTimeString(),
            category: evt.severity === 'critical' || evt.severity === 'high' ? 'predicted' : 'past',
            title: evt.event_type.replace(/_/g, ' '),
            zone: evt.zone_id || 'Zone C',
            conf: '94.2%',
            risk: evt.severity.toUpperCase(),
            text: `Payload: ${JSON.stringify(evt.payload)}. Ingest status: ${evt.status}.`,
            action: 'Inspect SCADA tag parameters',
            timeToInc: 'Immediate'
          }));
          setTimelineEvents(eventsList);
        }

      } catch (err) {
        if (!active) return;
        console.warn("Backend connection failed. Fallback to offline cache.", err.message);
        setBackendStatus('Offline: Using Cached Interface');
      } finally {
        if (active) setLoading(false);
      }
    };

    queryBackendData();

    // Real-time ticking loops
    const timer = setInterval(() => {
      setLiveTime(new Date())
      setEventsProcessed(prev => prev + Math.floor(Math.random() * 4) + 1)
    }, 2500);

    return () => {
      active = false;
      clearInterval(timer);
    }
  }, [setSelectedContext]);

  // Synchronized Selection Handler
  const handleSelectContext = (type, id, data) => {
    setSelectedContext({ type, id, data });
    
    // Automatically focus the Digital Twin scene coordinates if twin tab is active
    if (type === 'machine') {
      setSelectedEquipment(data);
    }

    // Auto routing when selecting specific cards to help operator visual mapping
    if (type === 'risk') {
      setActiveTab('predictions');
    } else if (type === 'sensor' || type === 'worker' || type === 'machine') {
      // Direct twin focus for inspect
      setActiveTab('twin');
    }
  }

  // Incident Investigation action trigger
  const handleOpenInvestigation = (type, id, data) => {
    // Determine context data mapping
    const riskData = risks.find(r => r.id === 'RSK-104') || risks[0];
    setSelectedContext({
      type: type || 'risk',
      id: id || 'RSK-104',
      data: data || riskData
    });
    setActiveTab('investigate');
  }

  // Ticking playback scrubber mechanism
  useEffect(() => {
    let playbackTimer = null;
    if (isReplayPlaying) {
      playbackTimer = setInterval(() => {
        setReplayProgress(prev => {
          if (prev >= 100) return 0;
          return prev + 2;
        });
      }, 300);
    }
    return () => clearInterval(playbackTimer);
  }, [isReplayPlaying]);

  // Compute live interpolated telemetry metrics during replay scrubbing
  const interpolatedTelemetry = useMemo(() => {
    const scale = replayProgress / 100;
    const tempVal = (42.4 + scale * 100).toFixed(1);
    const pressureVal = (1.0 + scale * 23.8).toFixed(1);
    const vibrationVal = (1.2 + scale * 10.2).toFixed(1);
    const riskVal = (2.1 + scale * 92.1).toFixed(1);
    
    let statusStr = 'NOMINAL';
    if (replayProgress > 40 && replayProgress <= 75) statusStr = 'WARNING';
    else if (replayProgress > 75) statusStr = 'CRITICAL';

    return {
      temp: `${tempVal}°C`,
      pressure: `${pressureVal} bar`,
      vibration: `${vibrationVal} mm/s`,
      risk: `${riskVal}%`,
      status: statusStr
    };
  }, [replayProgress]);

  // Resolve Contextual Zone data (Machines, workers, permits inside the selected zone)
  const resolvedZoneContext = useMemo(() => {
    if (!selectedContext || !selectedContext.id) return null;

    const id = String(selectedContext.id).toUpperCase();
    const isZoneC = id.includes('C') || id.includes('104') || id.includes('TANK-04') || id.includes('RSK-104') || id.includes('SNSR-T104') || id.includes('W-124') || id.includes('VALVE-12') || id.includes('804');
    
    return {
      zoneName: isZoneC ? 'Sector C: Reactor Tank core' : 'Sector B: Compressors Rig',
      machines: isZoneC 
        ? [ { id: 'TANK-04', status: 'CRITICAL', name: 'Thermal Reactor Vessel' }, { id: 'VALVE-01', status: 'NOMINAL', name: 'Emergency Depressurization' } ]
        : [ { id: 'PUMP-06', status: 'WARNING', name: 'Rig-12 Hydraulic Pump' }, { id: 'VALVE-12', status: 'WARNING', name: 'Aux Cooling Bypass' } ],
      workers: isZoneC
        ? [ { id: 'W-124', name: 'R. Madhu', role: 'Safety Operator', device: 'Smartband #124', status: 'In Zone C' } ]
        : [ { id: 'W-106', name: 'K. Kaushik', role: 'Maintenance Lead', device: 'Smartband #106', status: 'In Zone B' } ],
      permits: isZoneC
        ? [ { id: 'PTW-804', type: 'Hot Work', status: 'ACTIVE', desc: 'Core catalyst weld check' } ]
        : [ { id: 'PTW-612', type: 'General Cold Work', status: 'APPROVED', desc: 'Compressor belt calibration' } ],
      maintenance: isZoneC
        ? [ { task: 'MAINT-204', type: 'Vessel Gasket check', status: 'SUSPENDED' } ]
        : [ { task: 'MAINT-102', type: 'Shaft lubrication calibration', status: 'IN_PROGRESS' } ],
      sensors: isZoneC
        ? [ { id: 'SNSR-T104', type: 'Thermal', val: '142.4°C' }, { id: 'SNSR-P104', type: 'Pressure', val: '24.8 bar' } ]
        : [ { id: 'SNSR-V120', type: 'Vibration', val: '7.8 mm/s' }, { id: 'SNSR-T202', type: 'Thermal', val: '88.2°C' } ],
      hazards: isZoneC
        ? [ 'Thermal vessel runaway threat envelope', 'Hot work proximity deviation' ]
        : [ 'Vibration displacement mechanical hazard' ],
      riskScore: isZoneC ? '94.2%' : '14.2%',
      temp: isZoneC ? '142.4°C' : '88.2°C',
      pressure: isZoneC ? '24.8 bar' : '4.8 bar'
    };
  }, [selectedContext]);

  // Sync selectedContext to Response & Recovery & Asset Health Orchestration Center states (Phase 5)
  useEffect(() => {
    if (selectedContext) {
      const id = String(selectedContext.id).toUpperCase();
      if (id.includes('TANK-04') || id.includes('104') || id.includes('ZONE C') || id.includes('RSK-104') || id.includes('W-124')) {
        setSelectedAssetId('TANK-04');
        setResponseIncident({
          id: 'INC-2026-104',
          severity: 'CRITICAL',
          status: 'UNDER RESPONSE',
          zone: 'Zone C - Tank-04',
          equipment: 'TANK-04 (Thermal Reactor)',
          detectionTime: '08:24:02 UTC',
          timeSince: '8 mins',
          riskScore: '94.2%',
          escalationProb: '82.5%',
          commander: 'Commander S. Kumar',
          plan: 'Reactor Thermal Runaway Protocol B-4'
        });
        setResponsePlaybook([
          { label: 'Incident Detected', status: 'Completed', time: '08:24:02' },
          { label: 'Supervisor Notified', status: 'Completed', time: '08:24:10' },
          { label: 'Stop Pump (PUMP-01)', status: 'Completed', time: '08:24:18' },
          { label: 'Close Isolation Valve (VALVE-01)', status: 'Running', time: '08:24:35' },
          { label: 'Activate Fire Suppression', status: 'Pending', time: '' },
          { label: 'Shutdown Electrical Feed', status: 'Pending', time: '' },
          { label: 'Evacuate Workers (R. Madhu)', status: 'Pending', time: '' },
          { label: 'Isolate Zone C boundaries', status: 'Pending', time: '' },
          { label: 'Verify Gas Levels (LEL normal)', status: 'Pending', time: '' },
          { label: 'Restart Safe Operations', status: 'Pending', time: '' }
        ]);
        setResponseTimeline([
          { time: '08:31:12', type: 'SUPPRESSION', message: 'Foam suppressor valves armed on deck level.' },
          { time: '08:30:18', type: 'VALVE', message: 'Valve V-09 successfully isolated Catalyst core.' },
          { time: '08:30:10', type: 'NOTIFICATION', message: 'Supervisor commander dispatched active warning alert.' },
          { time: '08:24:04', type: 'AI ENGINE', message: 'AI Engine generated compound threat risk RSK-104.' },
          { time: '08:24:02', type: 'SCADA', message: 'Critical gas temperature exceeded threshold limit (+12.4°C).' }
        ]);

        setRecoveryIncident({
          id: 'REC-2026-104',
          incidentRef: 'INC-2026-104',
          progress: 45,
          phase: 'Equipment Inspection',
          downtime: '42 mins',
          estRemaining: '1h 15m',
          lead: 'Lead Engineer A. Roy',
          priority: 'HIGH',
          readiness: 78
        });
        setRecoveryChecklist([
          { label: 'Incident Contained', status: 'Completed' },
          { label: 'Equipment Shutdown Verified', status: 'Completed' },
          { label: 'Gas Levels Safe', status: 'Completed' },
          { label: 'Pressure Stable', status: 'Completed' },
          { label: 'Electrical Isolation Removed', status: 'Running' },
          { label: 'Mechanical Inspection Complete', status: 'Pending' },
          { label: 'Safety Officer Approval', status: 'Pending' },
          { label: 'Supervisor Approval', status: 'Pending' },
          { label: 'Operations Approval', status: 'Pending' },
          { label: 'Restart Equipment', status: 'Pending' },
          { label: 'Resume Production', status: 'Pending' }
        ]);
        setRecoveryEquipment([
          { asset: 'TANK-04', opStatus: 'Offline', inspectStatus: 'In Progress', maintRequired: 'Thermal sensor calibration', estRestart: '45 mins', health: '21%', lastInspect: '08:15', engineer: 'M. Vance' },
          { asset: 'PUMP-06', opStatus: 'Nominal', inspectStatus: 'Complete', maintRequired: 'Shaft realignment validation', estRestart: 'Restored', health: '98%', lastInspect: '08:22', engineer: 'P. Kent' },
          { asset: 'Valve V-09', opStatus: 'Restricted', inspectStatus: 'Complete', maintRequired: 'None', estRestart: 'Restored', health: '100%', lastInspect: '08:10', engineer: 'M. Vance' },
          { asset: 'Compressor C-12', opStatus: 'Nominal', inspectStatus: 'Complete', maintRequired: 'Filter swap', estRestart: 'Restored', health: '97%', lastInspect: '08:00', engineer: 'P. Kent' }
        ]);
        setRecoveryTimeline([
          { time: '13:30', type: 'INSPECTION', message: 'Mechanical inspect team deployed to deck.' },
          { time: '13:20', type: 'GAS NORMAL', message: 'LEL gas concentration registers nominal levels (0.01% LEL).' },
          { time: '13:16', type: 'ISOLATED', message: 'Reactor Tank-04 electrical isolations armed.' },
          { time: '13:10', type: 'CONTAINMENT', message: 'Thermal runaway peak contained via cooling bypass lines.' }
        ]);
        
        if (selectedContext.type === 'risk') {
          setActiveTab('response');
        } else if (selectedContext.type === 'machine') {
          setActiveTab('assets');
        }
      } else if (id.includes('PUMP-06') || id.includes('NODE-06') || id.includes('202') || id.includes('ZONE B') || id.includes('RSK-202') || id.includes('W-106')) {
        setSelectedAssetId('PUMP-06');
        setResponseIncident({
          id: 'INC-2026-202',
          severity: 'HIGH',
          status: 'ACTIVE',
          zone: 'Zone B - Rig-12',
          equipment: 'PUMP-06 (Hydraulic Pump)',
          detectionTime: '08:18:47 UTC',
          timeSince: '14 mins',
          riskScore: '14.2%',
          escalationProb: '35.4%',
          commander: 'Commander S. Kumar',
          plan: 'Rotor displacement boundary correction Plan C'
        });
        setResponsePlaybook([
          { label: 'Vibration Exceedance Logged', status: 'Completed', time: '08:18:47' },
          { label: 'Smartband Proximity Breach Alarm', status: 'Completed', time: '08:19:00' },
          { label: 'Calibrate pump shaft alignment', status: 'Running', time: '08:20:10' },
          { label: 'Grease motor bearing housing', status: 'Pending', time: '' }
        ]);
        setResponseTimeline([
          { time: '08:20:10', type: 'MAINTENANCE', message: 'Rotor shaft alignment calibration task started.' },
          { time: '08:19:00', type: 'PROXIMITY', message: 'Smartband proximity breach alert logged for Sector B mechanical bounds.' },
          { time: '08:18:47', type: 'SCADA', message: 'Vibration displacement sensor SNSR-V120 exceeded threshold limit (7.8 mm/s).' }
        ]);

        setRecoveryIncident({
          id: 'REC-2026-202',
          incidentRef: 'INC-2026-202',
          progress: 80,
          phase: 'Safety Verification',
          downtime: '18 mins',
          estRemaining: '20 mins',
          lead: 'Lead Engineer A. Roy',
          priority: 'MEDIUM',
          readiness: 95
        });
        setRecoveryChecklist([
          { label: 'Incident Contained', status: 'Completed' },
          { label: 'Equipment Shutdown Verified', status: 'Completed' },
          { label: 'Gas Levels Safe', status: 'Completed' },
          { label: 'Pressure Stable', status: 'Completed' },
          { label: 'Electrical Isolation Removed', status: 'Completed' },
          { label: 'Mechanical Inspection Complete', status: 'Completed' },
          { label: 'Safety Officer Approval', status: 'Running' },
          { label: 'Supervisor Approval', status: 'Pending' }
        ]);
        setRecoveryEquipment([
          { asset: 'PUMP-06', opStatus: 'Nominal', inspectStatus: 'Complete', maintRequired: 'None', estRestart: 'Restored', health: '98%', lastInspect: '08:22', engineer: 'P. Kent' }
        ]);
        setRecoveryTimeline([
          { time: '13:45', type: 'COMPLETED', message: 'Rotor shaft alignment calibration complete.' },
          { time: '13:30', type: 'INSPECTION', message: 'Bearing casing inspection complete.' }
        ]);
        
        if (selectedContext.type === 'risk') {
          setActiveTab('response');
        } else if (selectedContext.type === 'machine') {
          setActiveTab('assets');
        }
      }
    }
  }, [selectedContext, setActiveTab]);





  const handleCameraOp = (op) => {
    const timestamp = new Date().toLocaleTimeString()
    setSyncLogs(prev => [
      ...prev.slice(1),
      { id: Date.now(), text: `[OPERATOR] Camera operation executed: ${op} at ${timestamp}`, type: 'success' }
    ])
  }

  const handleReturnToBriefing = () => {
    window.scrollTo(0, 0)
    setProgressState(0)
    setView('briefing')
  }

  const handleSort = (col) => {
    const isAsc = sortCol === col ? !sortAsc : true
    setSortCol(col)
    setSortAsc(isAsc)
    const sorted = [...sensors].sort((a, b) => {
      const valA = a[col]
      const valB = b[col]
      if (typeof valA === 'number') {
        return isAsc ? valA - valB : valB - valA
      }
      return isAsc ? String(valA).localeCompare(String(valB)) : String(valB).localeCompare(String(valA))
    })
    setSensors(sorted)
  }

  const filteredSensors = useMemo(() => {
    return sensors.filter(s => {
      const matchSearch = s.id.toLowerCase().includes(search.toLowerCase()) || 
                          s.location.toLowerCase().includes(search.toLowerCase()) ||
                          s.type.toLowerCase().includes(search.toLowerCase())
      const matchStatus = statusFilter === 'ALL' ? true : s.status === statusFilter
      return matchSearch && matchStatus
    })
  }, [sensors, search, statusFilter])

  const filteredTimelineEvents = useMemo(() => {
    return timelineEvents.filter(e => {
      if (timelineFilter === 'ALL') return true
      if (timelineFilter === 'CRITICAL') return e.risk === 'CRITICAL'
      if (timelineFilter === 'WARNING') return e.risk === 'WARNING'
      if (timelineFilter === 'NOMINAL') return e.risk === 'NOMINAL' || e.risk === 'INFO'
      return true
    })
  }, [timelineEvents, timelineFilter])

  const handleAcknowledgeAlert = (id) => {
    setAlerts(prev => prev.map(a => a.id === id ? { ...a, ack: true } : a))
  }

  const heatmapData = useMemo(() => {
    switch (heatmapMetric) {
      case 'gas':
        return {
          title: 'Catalyst Gas Concentration (ppm)',
          scale: '0 - 100 ppm',
          avg: '14.8 ppm',
          zones: [
            { id: 'A', name: 'Sector A: Reaction Catalyst', color: '#F59E0B', val: '12.4 ppm', desc: 'Organic solvents' },
            { id: 'B', name: 'Sector B: Compressors Rig', color: '#10B981', val: '2.1 ppm', desc: 'Nominal baseline' },
            { id: 'C', name: 'Sector C: Reactor Tank core', color: '#007CFF', val: '0.4 ppm', desc: 'Purged' },
            { id: 'D', name: 'Sector D: Electrical station', color: '#007CFF', val: '0.1 ppm', desc: 'Secure' }
          ],
          hotspots: [
            { loc: 'Zone A - Pipe joint #3', val: '24.1 ppm', conf: '94%', response: 'Deploy sensor technician to examine structural gaskets.' },
            { loc: 'Zone B - Compressor exhaust', val: '12.8 ppm', conf: '81%', response: 'Routine ventilation sweep scheduled.' }
          ]
        }
      case 'press':
        return {
          title: 'Hydraulic System Pressure (bar)',
          scale: '0 - 50 bar',
          avg: '11.3 bar',
          zones: [
            { id: 'A', name: 'Sector A: Reaction Catalyst', color: '#F59E0B', val: '14.2 bar', desc: 'Standard operating' },
            { id: 'B', name: 'Sector B: Compressors Rig', color: '#007CFF', val: '2.1 bar', desc: 'Standby' },
            { id: 'C', name: 'Sector C: Reactor Tank core', color: '#EF4444', val: '24.8 bar', desc: 'Over-pressure threshold' },
            { id: 'D', name: 'Sector D: Electrical station', color: '#007CFF', val: '0.0 bar', desc: 'Atmospheric' }
          ],
          hotspots: [
            { loc: 'Zone C - Tank-04 Core Valve', val: '24.8 bar', conf: '99%', response: 'Emergency bypass: Trigger auxiliary cooling valves.' },
            { loc: 'Zone A - Catalyst Pump Core', val: '14.2 bar', conf: '89%', response: 'Observe outlet pressure differential indicator.' }
          ]
        }
      case 'stress':
        return {
          title: 'Structural Strain Coefficients (μm/m)',
          scale: '0 - 1000 μm/m',
          avg: '124 μm/m',
          zones: [
            { id: 'A', name: 'Sector A: Reaction Catalyst', color: '#10B981', val: '45 μm/m', desc: 'Rigid platform' },
            { id: 'B', name: 'Sector B: Compressors Rig', color: '#F59E0B', val: '320 μm/m', desc: 'Vibratory load shift' },
            { id: 'C', name: 'Sector C: Reactor Tank core', color: '#10B981', val: '112 μm/m', desc: 'Symmetrical expand' },
            { id: 'D', name: 'Sector D: Electrical station', color: '#10B981', val: '12 μm/m', desc: 'Zero drift' }
          ],
          hotspots: [
            { loc: 'Zone B - Compressor Rig Shaft', val: '320 μm/m', conf: '88%', response: 'Calibrate pump shaft alignment and grease motor housing.' },
            { loc: 'Zone C - Vessel foundation ring', val: '112 μm/m', conf: '74%', response: 'Monitor strain gauge readings on next shift.' }
          ]
        }
      case 'occup':
        return {
          title: 'Personnel Location Occupancy Density',
          scale: '0 - 10 Personnel',
          avg: '4 Active smartbands',
          zones: [
            { id: 'A', name: 'Sector A: Reaction Catalyst', color: '#10B981', val: '0 smartbands', desc: 'Cleared zone' },
            { id: 'B', name: 'Sector B: Compressors Rig', color: '#F59E0B', val: '1 smartband', desc: 'Maintenance' },
            { id: 'C', name: 'Sector C: Reactor Tank core', color: '#007CFF', val: '0 smartbands', desc: 'Bypassed' },
            { id: 'D', name: 'Sector D: Electrical station', color: '#EF4444', val: '3 smartbands', desc: 'Shift rotation' }
          ],
          hotspots: [
            { loc: 'Zone D - Electrical Substation Room', val: '3 Smartbands', conf: '100%', response: 'Log crew names: R. Madhu, K. Kaushik, S. Nair.' },
            { loc: 'Zone B - Rig-12 Platform Gantry', val: '1 Smartband', conf: '99%', response: 'Confirm Hot Work Permit pt-804 verification.' }
          ]
        }
      case 'temp':
      default:
        return {
          title: 'Thermal Core Readings (°C)',
          scale: '0 - 400°C',
          avg: '68.4°C',
          zones: [
            { id: 'A', name: 'Sector A: Reaction Catalyst', color: '#10B981', val: '42°C', desc: 'Ambient cooling active' },
            { id: 'B', name: 'Sector B: Compressors Rig', color: '#F59E0B', val: '88°C', desc: 'Compressor node warning' },
            { id: 'C', name: 'Sector C: Reactor Tank core', color: '#EF4444', val: '142°C', desc: 'Vessel anomaly spike' },
            { id: 'D', name: 'Sector D: Electrical station', color: '#007CFF', val: '38°C', desc: 'Cabinet nominal' }
          ],
          hotspots: [
            { loc: 'Zone C - Tank-04 Reactor Vessel', val: '142.4°C', conf: '94%', response: 'Depressurize and activate Zone C aux cooling bypass valves.' },
            { loc: 'Zone B - Compressor Rig Node-06', val: '88.2°C', conf: '88%', response: 'Calibrate pump shaft alignment and grease motor housing.' }
          ]
        }
    }
  }, [heatmapMetric])

  // Context Inspector Renderer helper
  const renderContextInspector = () => {
    if (!selectedContext || !selectedContext.id) {
      return (
        <div style={{ flex: 1, display: 'flex', justifyContent: 'center', alignItems: 'center', textAlign: 'center', padding: '1rem' }}>
          <p style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', fontFamily: 'var(--font-mono)', lineHeight: '1.4' }}>
            SELECT AN ENTITY ANYWHERE (3D MODEL, SENSORS LIST, RISKS INDEX, OR WORKERS) TO INITIALIZE OPERATIONAL AUDITS.
          </p>
        </div>
      );
    }

    const { type, id, data } = selectedContext;
    const isCritical = data?.status === 'CRITICAL' || data?.risk_level === 'CRITICAL' || id.includes('RSK-104') || id.includes('TANK-04');
    const isWarning = data?.status === 'WARNING' || data?.risk_level === 'WARNING' || id.includes('PUMP-06');

    return (
      <div key={id} className="inspector-fade-container" style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem', fontSize: '0.75rem', padding: '0.2rem' }}>
        
        {/* Header Classification Tag */}
        <div style={{ borderBottom: '1px solid var(--border-color)', paddingBottom: '0.5rem', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <div>
            <span style={{ fontSize: '0.6rem', fontFamily: 'var(--font-mono)', color: 'var(--text-secondary)' }}>ENTITY CLASS: {type.toUpperCase()}</span>
            <h4 style={{ fontSize: '0.85rem', fontWeight: 600, color: 'var(--text-primary)', marginTop: '0.15rem' }}>{data?.name || data?.type || id}</h4>
          </div>
          <span className={`badge-status ${isCritical ? 'danger' : isWarning ? 'warning' : ''}`} style={{ fontSize: '0.55rem', padding: '0.1rem 0.35rem' }}>
            {data?.status || data?.risk_level || 'NOMINAL'}
          </span>
        </div>

        {/* MACHINE context */}
        {type === 'machine' && data && (
          <>
            <div className="telemetry-row"><span className="telemetry-label">Machine ID</span><span className="telemetry-value" style={{ fontFamily: 'var(--font-mono)' }}>{data.id}</span></div>
            <div className="telemetry-row"><span className="telemetry-label">Temperature</span><span className="telemetry-value">{data.temp}</span></div>
            <div className="telemetry-row"><span className="telemetry-label">Pressure</span><span className="telemetry-value">{data.pressure}</span></div>
            <div className="telemetry-row"><span className="telemetry-label">Vibration</span><span className="telemetry-value">{data.vibration}</span></div>
            
            <div style={{ borderTop: '1px dashed var(--border-color)', paddingTop: '0.5rem', marginTop: '0.25rem' }}>
              <div className="telemetry-row"><span className="telemetry-label">Connected Sensors</span><span className="telemetry-value text-ai">SNSR-T104, SNSR-P104</span></div>
              <div className="telemetry-row"><span className="telemetry-label">Maintenance RUL</span><span className="telemetry-value text-success">{data.rul}</span></div>
              <div className="telemetry-row"><span className="telemetry-label">Last Inspected</span><span className="telemetry-value">{data.last}</span></div>
              <div className="telemetry-row"><span className="telemetry-label">Active Risks</span><span className={`telemetry-value ${isCritical ? 'text-danger' : 'text-primary'}`} style={{ fontWeight: 600 }}>{data.risk}</span></div>
            </div>

            <div style={{ display: 'flex', gap: '0.5rem', marginTop: '0.25rem' }}>
              <button 
                className="btn-industrial" 
                style={{ flex: 1, padding: '0.3rem', fontSize: '0.7rem' }}
                onClick={() => handleOpenInvestigation('machine', data.id, data)}
              >
                Investigate Anomaly
              </button>
            </div>
          </>
        )}

        {/* SENSOR context */}
        {type === 'sensor' && (
          <>
            <div className="telemetry-row"><span className="telemetry-label">Sensor Type</span><span className="telemetry-value text-primary">{data?.type || 'Thermal'}</span></div>
            <div className="telemetry-row"><span className="telemetry-label">Current Reading</span><span className="telemetry-value" style={{ fontWeight: 600 }}>{data?.val} {data?.unit}</span></div>
            <div className="telemetry-row"><span className="telemetry-label">Reading Trend</span><span className={`telemetry-value ${data?.trend === 'UP' ? 'text-danger' : 'text-secondary'}`}>{data?.trend || 'STABLE'}</span></div>
            <div className="telemetry-row"><span className="telemetry-label">Calibration State</span><span className="telemetry-value text-success">{data?.calib || 'VALIDATED'}</span></div>
            
            <div style={{ borderTop: '1px dashed var(--border-color)', paddingTop: '0.5rem', marginTop: '0.25rem' }}>
              <div className="telemetry-row">
                <span className="telemetry-label">Associated Asset</span>
                <button 
                  className="btn-industrial" 
                  style={{ padding: '0.2rem 0.4rem', fontSize: '0.65rem' }}
                  onClick={() => {
                    const matchNode = twinHierarchy.tanks.find(t => t.id === data?.parent) || twinHierarchy.pumps.find(p => p.id === data?.parent);
                    if (matchNode) handleSelectContext('machine', matchNode.id, matchNode);
                  }}
                >
                  {data?.parent || 'TANK-04'}
                </button>
              </div>
              <div className="telemetry-row"><span className="telemetry-label">Last Transmission</span><span className="telemetry-value">08:24:02 UTC</span></div>
            </div>
          </>
        )}

        {/* ZONE context */}
        {type === 'zone' && resolvedZoneContext && (
          <>
            <div className="telemetry-row"><span className="telemetry-label">Zone ID</span><span className="telemetry-value" style={{ fontFamily: 'var(--font-mono)' }}>{id}</span></div>
            <div className="telemetry-row"><span className="telemetry-label">Zone Name</span><span className="telemetry-value">{resolvedZoneContext.zoneName}</span></div>
            <div className="telemetry-row"><span className="telemetry-label">Zone Risk Index</span><span className={`telemetry-value ${isCritical ? 'text-danger' : 'text-success'}`} style={{ fontWeight: 600 }}>{resolvedZoneContext.riskScore}</span></div>
            <div className="telemetry-row"><span className="telemetry-label">LEL Environment</span><span className="telemetry-value">0.1% LEL (Nominal)</span></div>

            <div style={{ display: 'flex', gap: '0.5rem', marginTop: '0.25rem' }}>
              <button 
                className="btn-industrial" 
                style={{ flex: 1, padding: '0.3rem', fontSize: '0.7rem' }}
                onClick={() => handleOpenInvestigation('zone', id, {})}
              >
                Investigate Zone
              </button>
            </div>
          </>
        )}

        {/* WORKER context */}
        {type === 'worker' && data && (
          <>
            <div className="telemetry-row"><span className="telemetry-label">Worker Name</span><span className="telemetry-value" style={{ fontWeight: 600 }}>{data.name}</span></div>
            <div className="telemetry-row"><span className="telemetry-label">Role Class</span><span className="telemetry-value">{data.role}</span></div>
            <div className="telemetry-row"><span className="telemetry-label">Smart wearable</span><span className="telemetry-value text-ai">{data.device}</span></div>
            <div className="telemetry-row"><span className="telemetry-label">PPE Shield Status</span><span className="telemetry-value text-success">100% CONFORMING</span></div>
          </>
        )}

        {/* RISK context */}
        {type === 'risk' && data && (
          <>
            <div className="telemetry-row"><span className="telemetry-label">Severity</span><span className={isCritical ? 'text-danger' : 'text-warning'} style={{ fontWeight: 600 }}>{data.risk_level}</span></div>
            <div className="telemetry-row"><span className="telemetry-label">Confidence score</span><span className="text-ai" style={{ fontWeight: 600 }}>{data.confidence}</span></div>
            <div className="telemetry-row"><span className="telemetry-label">Triggered Rule</span><span className="telemetry-value text-warning">{data.rule_name}</span></div>
            
            <div style={{ borderTop: '1px dashed var(--border-color)', paddingTop: '0.5rem', marginTop: '0.25rem' }}>
              <div style={{ fontSize: '0.6rem', color: 'var(--text-secondary)' }}>ROOT CAUSE ANALYSIS:</div>
              <p style={{ fontSize: '0.65rem', color: 'var(--text-primary)', marginTop: '0.15rem', lineHeight: '1.3' }}>
                {data.root_cause}
              </p>
            </div>

            <div style={{ display: 'flex', gap: '0.5rem', marginTop: '0.25rem' }}>
              <button 
                className="btn-industrial" 
                style={{ flex: 1, padding: '0.3rem', fontSize: '0.7rem', borderColor: 'var(--accent-ai)' }}
                onClick={() => handleOpenInvestigation('risk', data.id, data)}
              >
                Launch Workspace
              </button>
            </div>
          </>
        )}

      </div>
    );
  }

  return (
    <div className="dashboard-screen">
      <div className="crt-overlay" />

      {/* ====================================================================
         TOP NAVIGATION BAR
         ==================================================================== */}
      <header className="dashboard-header">
        <div style={{ display: 'flex', alignItems: 'center', gap: '2.5rem' }}>
          <div className="hud-logo">
            ARGUS <span className="hud-logo-sub">MC_OS_V1.9</span>
          </div>

          <div style={{ display: 'flex', gap: '1.25rem', alignItems: 'center', borderLeft: '1px solid var(--border-color)', paddingLeft: '2rem' }}>
            <div style={{ fontSize: '0.75rem', fontFamily: 'var(--font-mono)' }}>
              <span className="text-secondary">FACILITY:</span> CO-LOC_04
            </div>
            <div style={{ fontSize: '0.75rem', fontFamily: 'var(--font-mono)' }}>
              <span className="text-secondary">WORKERS:</span> {dashboardStats.connectedWorkers} ON-SITE
            </div>
            <div style={{ fontSize: '0.75rem', fontFamily: 'var(--font-mono)' }}>
              <span className="text-secondary">INFERENCE:</span> <span className="text-ai" style={{ fontWeight: 600 }}>{telemetryMeta.inferenceLatency}</span>
            </div>
          </div>

          {/* BREADCRUMB TRAIL (Phase 5 Polish) */}
          <div className="hud-breadcrumbs" style={{ marginLeft: '1rem' }}>
            <span>Mission Control</span>
            <ChevronRight size={10} className="crumb-sep" />
            <span className="crumb-item">{navItems.find(i => i.id === activeTab)?.label || 'Overview'}</span>
            {selectedContext && selectedContext.id && (
              <>
                <ChevronRight size={10} className="crumb-sep" />
                <span className="crumb-item" style={{ color: 'var(--accent-ai)' }}>{selectedContext.id}</span>
              </>
            )}
          </div>
        </div>

        <div style={{ display: 'flex', gap: '1.5rem', alignItems: 'center' }}>
          
          {/* SEARCH & COMMAND PALETTE TRIGGER (Ctrl + K) */}
          <button 
            className="btn-industrial" 
            style={{ display: 'flex', alignItems: 'center', gap: '0.4rem', padding: '0.4rem 0.6rem', fontSize: '0.7rem' }}
            onClick={() => setCommandPaletteOpen(true)}
          >
            <Search size={12} />
            <span>Search...</span>
            <span style={{ fontSize: '0.5rem', background: 'rgba(255,255,255,0.08)', padding: '0.05rem 0.25rem', borderRadius: '2px', fontFamily: 'var(--font-mono)' }}>Ctrl+K</span>
          </button>

          {/* NOTIFICATION CENTER BUTTON & POPOVER */}
          <div style={{ position: 'relative' }}>
            <button 
              className="btn-industrial" 
              style={{ padding: '0.4rem 0.6rem', fontSize: '0.7rem', display: 'flex', alignItems: 'center', gap: '0.3rem', position: 'relative' }}
              onClick={() => setNotificationCenterOpen(!notificationCenterOpen)}
            >
              <Bell size={12} />
              {notificationsList.filter(n => !n.read).length > 0 && (
                <span style={{ width: '6px', height: '6px', borderRadius: '50%', background: 'var(--accent-danger)', position: 'absolute', top: '4px', right: '4px' }} />
              )}
            </button>

            {notificationCenterOpen && (
              <div className="notification-popover" style={{ padding: '0.75rem' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', borderBottom: '1px solid var(--border-color)', paddingBottom: '0.4rem', marginBottom: '0.5rem' }}>
                  <span style={{ fontSize: '0.65rem', fontWeight: 'bold', fontFamily: 'var(--font-mono)' }}>NOTIFICATION CENTER</span>
                  <button 
                    className="btn-industrial" 
                    style={{ fontSize: '0.5rem', padding: '0.1rem 0.3rem' }}
                    onClick={() => setNotificationsList(prev => prev.map(n => ({ ...n, read: true })))}
                  >
                    Mark Read
                  </button>
                </div>

                <div style={{ display: 'flex', gap: '0.2rem', marginBottom: '0.5rem' }}>
                  {['ALL', 'CRITICAL', 'WARNING', 'SYSTEM'].map(f => (
                    <button 
                      key={f} 
                      className="btn-industrial" 
                      style={{ padding: '0.1rem 0.3rem', fontSize: '0.5rem', background: notificationFilter === f ? 'rgba(0,124,255,0.08)' : 'transparent' }}
                      onClick={() => setNotificationFilter(f)}
                    >
                      {f}
                    </button>
                  ))}
                </div>

                <div style={{ maxHeight: '200px', overflowY: 'auto', display: 'flex', flexDirection: 'column', gap: '0.35rem' }}>
                  {notificationsList
                    .filter(n => notificationFilter === 'ALL' || n.type === notificationFilter)
                    .map(n => (
                      <div key={n.id} style={{ fontSize: '0.6rem', borderBottom: '1px dashed rgba(255,255,255,0.03)', paddingBottom: '0.25rem', opacity: n.read ? 0.6 : 1 }}>
                        <div style={{ display: 'flex', justifyContent: 'space-between', fontWeight: 'bold' }}>
                          <span style={{ color: n.type === 'CRITICAL' ? 'var(--accent-danger)' : (n.type === 'WARNING' ? 'var(--accent-warning)' : 'var(--accent-ai)') }}>{n.title}</span>
                          <span style={{ color: 'var(--text-disabled)', fontSize: '0.5rem' }}>{n.time}</span>
                        </div>
                        <div style={{ color: 'var(--text-secondary)', marginTop: '0.1rem' }}>{n.desc}</div>
                      </div>
                    ))}
                </div>
              </div>
            )}
          </div>

          <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', borderRight: '1px solid var(--border-color)', paddingRight: '1.5rem' }}>
            <span className={`telemetry-pulse-dot`} style={{ 
              backgroundColor: backendStatus === 'Connected' ? 'var(--accent-success)' : 'var(--accent-warning)',
              boxShadow: backendStatus === 'Connected' ? '0 0 8px var(--accent-success)' : '0 0 8px var(--accent-warning)'
            }} />
            <span style={{ fontSize: '0.7rem', fontFamily: 'var(--font-mono)', fontWeight: 600 }}>
              BACKEND: {backendStatus === 'Connected' ? 'CONNECTED' : 'OFFLINE (CACHED)'}
            </span>
          </div>

          {/* FLOATING COMMAND BADGE (Phase 5) */}
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.4rem', borderRight: '1px solid var(--border-color)', paddingRight: '1.5rem' }}>
            <span className="telemetry-pulse-dot" style={{ 
              backgroundColor: responseIncident.severity === 'CRITICAL' ? 'var(--accent-danger)' : (responseIncident.id ? 'var(--accent-warning)' : 'var(--text-disabled)'),
              boxShadow: responseIncident.severity === 'CRITICAL' ? '0 0 8px var(--accent-danger)' : (responseIncident.id ? '0 0 8px var(--accent-warning)' : 'none'),
              animation: responseIncident.severity === 'CRITICAL' ? 'blink 1.5s infinite' : 'none'
            }} />
            <span style={{ fontSize: '0.7rem', fontFamily: 'var(--font-mono)', fontWeight: 600, color: responseIncident.severity === 'CRITICAL' ? 'var(--accent-danger)' : (responseIncident.id ? 'var(--accent-warning)' : 'var(--text-secondary)') }}>
              COMMAND: {responseIncident.severity === 'CRITICAL' ? 'EMERGENCY RESPONSE' : (responseIncident.id ? 'RESPONSE ACTIVE' : 'NO ACTIVE RESPONSE')}
            </span>
          </div>
          
          <div style={{ fontSize: '0.8rem', fontFamily: 'var(--font-mono)', color: 'var(--text-primary)' }}>
            {liveTime.toLocaleTimeString()} UTC
          </div>

          <div style={{ display: 'flex', gap: '0.5rem', pointerEvents: 'auto', alignItems: 'center' }}>
            <button className="btn-industrial" style={{ padding: '0.4rem 0.8rem', fontSize: '0.7rem' }} onClick={handleReturnToBriefing}>
              Return to Briefing
            </button>

            {/* PROFILE DROPDOWN (Phase 5) */}
            <div style={{ position: 'relative', display: 'inline-block' }}>
              <button 
                className="btn-industrial" 
                style={{ 
                  display: 'flex', 
                  alignItems: 'center', 
                  gap: '0.5rem', 
                  padding: '0.4rem 0.6rem', 
                  fontSize: '0.7rem',
                  borderColor: profileDropdownOpen ? 'var(--border-active)' : 'var(--border-color)'
                }}
                onClick={() => setProfileDropdownOpen(!profileDropdownOpen)}
              >
                <div style={{ 
                  width: '16px', 
                  height: '16px', 
                  borderRadius: '50%', 
                  background: 'var(--accent-ai)', 
                  display: 'flex', 
                  alignItems: 'center', 
                  justifyContent: 'center',
                  color: '#07080a',
                  fontSize: '0.55rem',
                  fontWeight: 'bold'
                }}>
                  {user?.username?.substring(0, 1).toUpperCase() || 'U'}
                </div>
                <span>{user?.username || 'Operator'}</span>
                <span className="badge-status" style={{ fontSize: '0.45rem', padding: '0.02rem 0.2rem', margin: 0, textTransform: 'uppercase', borderColor: 'var(--accent-warning)', color: 'var(--accent-warning)' }}>
                  {user?.role || 'Guest'}
                </span>
              </button>

              {profileDropdownOpen && (
                <div style={{ 
                  position: 'absolute', 
                  right: 0, 
                  top: '100%', 
                  marginTop: '0.5rem', 
                  width: '200px', 
                  background: '#0c0e12', 
                  border: '1px solid var(--border-color)', 
                  padding: '0.75rem', 
                  zIndex: 1000, 
                  boxShadow: '0 8px 16px rgba(0,0,0,0.6)',
                  display: 'flex',
                  flexDirection: 'column',
                  gap: '0.6rem'
                }}>
                  <div style={{ borderBottom: '1px dashed var(--border-color)', paddingBottom: '0.5rem' }}>
                    <div style={{ fontSize: '0.55rem', color: 'var(--text-disabled)', fontFamily: 'var(--font-mono)' }}>AUTHENTICATED OPERATOR</div>
                    <strong style={{ fontSize: '0.75rem', color: 'var(--text-primary)' }}>{user?.username || 'Operator'}</strong>
                    <div style={{ fontSize: '0.6rem', color: 'var(--text-secondary)', marginTop: '0.15rem' }}>Role: {user?.role || 'Guest'}</div>
                  </div>

                  <div style={{ fontSize: '0.65rem', display: 'flex', flexDirection: 'column', gap: '0.3rem', color: 'var(--text-secondary)' }}>
                    <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                      <span>Preferences</span>
                      <span className="text-success" style={{ fontSize: '0.55rem', fontFamily: 'var(--font-mono)' }}>DEFAULT</span>
                    </div>
                    <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                      <span>Theme</span>
                      <span className="text-ai" style={{ fontSize: '0.55rem', fontFamily: 'var(--font-mono)' }}>FORGE_DARK</span>
                    </div>
                  </div>

                  <button 
                    className="btn-industrial" 
                    style={{ 
                      width: '100%', 
                      padding: '0.35rem', 
                      fontSize: '0.65rem', 
                      textAlign: 'center', 
                      borderColor: 'var(--accent-danger)', 
                      color: 'var(--accent-danger)' 
                    }}
                    onClick={() => {
                      logoutUser()
                      setProfileDropdownOpen(false)
                    }}
                  >
                    LOGOUT SESSION
                  </button>
                </div>
              )}
            </div>
          </div>
        </div>
      </header>

      {/* ====================================================================
         MAIN COMMAND CENTER CONTENT
         ==================================================================== */}
      <div className="dashboard-layout" style={{ gap: '1.5rem' }}>
        
        {/* LEFT NAVIGATION SIDEBAR */}
        <aside className="dashboard-sidebar-panel nav-core-scroll" style={{ width: '220px', pointerEvents: 'auto' }}>
          <div className="hud-widget nav-core-scroll" style={{ flex: 1, display: 'flex', flexDirection: 'column', gap: '1.5rem', background: 'rgba(12, 14, 18, 0.85)', pointerEvents: 'auto' }}>
            <div>
              <div className="hud-widget-title" style={{ position: 'sticky', top: 0, zIndex: 10, background: 'rgba(12, 14, 18, 0.95)', backdropFilter: 'blur(8px)', paddingTop: '0.2rem' }}>NAVIGATION CORE</div>
              <ul className="sidebar-nav-list">
                {navItems.map((item) => (
                  <li key={item.id} className="sidebar-nav-item">
                    <button 
                      className={`sidebar-nav-btn ${activeTab === item.id ? 'active' : ''}`}
                      onClick={() => {
                        setActiveTab(item.id)
                        setSelectedEquipment(null)
                      }}
                    >
                      {item.icon}
                      <span>{item.label}</span>
                    </button>
                  </li>
                ))}
              </ul>
            </div>

            <div style={{ marginTop: 'auto' }}>
              <div className="hud-widget-title">OS METADATA</div>
              <div className="telemetry-row">
                <span className="telemetry-label">Events</span>
                <span className="telemetry-value">{eventsProcessed.toLocaleString()}</span>
              </div>
              <div className="telemetry-row">
                <span className="telemetry-label">OS_V</span>
                <span className="telemetry-value">1.9.2</span>
              </div>
              <div className="telemetry-row">
                <span className="telemetry-label">Sec_L</span>
                <span className="telemetry-value text-success">HIGH</span>
              </div>
            </div>
          </div>
        </aside>

        {/* CENTER COLUMN WORKSPACE */}
        <main className="dashboard-main-view" style={{ flex: 1 }}>
          
          {/* TAB PANEL 1: OVERVIEW DASHBOARD (EXECUTIVE COMMAND CENTER) */}
          {activeTab === 'overview' && (
            <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem', height: '100%', overflowY: 'auto', paddingRight: '0.5rem' }}>
              
              {/* 1. EXECUTIVE KPI STRIP */}
              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(130px, 1fr))', gap: '0.75rem' }}>
                {[
                  { label: 'SAFETY SCORE', val: '99.98%', trend: '↑', color: 'var(--accent-success)', icon: <Shield size={13} />, spark: 'M0,10 L10,6 L20,8 L30,4 L45,2' },
                  { label: 'PLANT HEALTH', val: '96.2%', trend: '↓', color: 'var(--accent-warning)', icon: <Heart size={13} />, spark: 'M0,4 L10,6 L20,4 L30,8 L45,10' },
                  { label: 'ACTIVE RISKS', val: '2', trend: '↑', color: 'var(--accent-danger)', icon: <AlertTriangle size={13} />, spark: 'M0,10 L15,4 L30,8 L45,2' },
                  { label: 'ACTIVE WORKERS', val: '14', trend: '—', color: 'var(--accent-success)', icon: <Users size={13} />, spark: 'M0,6 L15,6 L30,6 L45,6' },
                  { label: 'ACTIVE PERMITS', val: '14', trend: '↑', color: 'var(--accent-ai)', icon: <FileText size={13} />, spark: 'M0,8 L10,8 L20,4 L30,3 L45,2' },
                  { label: 'ONLINE SENSORS', val: '14,957', trend: '—', color: 'var(--accent-success)', icon: <Database size={13} />, spark: 'M0,5 L15,5 L30,5 L45,5' },
                  { label: 'AI CONFIDENCE', val: '99.2%', trend: '↑', color: 'var(--accent-ai)', icon: <Shield size={13} />, spark: 'M0,8 L10,6 L20,7 L30,4 L45,2' },
                  { label: 'DATA FRESHNESS', val: '< 1s', trend: 'Live', color: 'var(--accent-success)', icon: <RefreshCw size={13} />, spark: 'M0,9 L10,5 L20,9 L30,3 L45,2' }
                ].map((kpi, idx) => (
                  <div key={idx} className="hud-widget" style={{ padding: '0.5rem 0.6rem', display: 'flex', flexDirection: 'column', gap: '0.2rem' }}>
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                      <span style={{ fontSize: '0.5rem', color: 'var(--text-disabled)', fontFamily: 'var(--font-mono)' }}>{kpi.label}</span>
                      <span style={{ color: kpi.color }}>{kpi.icon}</span>
                    </div>
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'baseline' }}>
                      <span style={{ fontSize: '1rem', fontWeight: 700, color: 'var(--text-primary)' }}>{kpi.val}</span>
                      <span style={{ fontSize: '0.6rem', color: kpi.color, fontFamily: 'var(--font-mono)' }}>{kpi.trend}</span>
                    </div>
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginTop: '0.15rem' }}>
                      <svg width="45" height="12" style={{ overflow: 'visible' }}>
                        <path d={kpi.spark} fill="none" stroke={kpi.color} strokeWidth="1.2" />
                      </svg>
                      <span style={{ fontSize: '0.45rem', color: 'var(--text-disabled)' }}>Updated 0s ago</span>
                    </div>
                  </div>
                ))}
              </div>

              {/* TWO COLUMN GRID MAPPING OVERVIEW STATS */}
              <div style={{ display: 'grid', gridTemplateColumns: '1.6fr 1fr', gap: '1rem' }}>
                
                {/* LEFT COLUMN: Circular status, parameters, geographic zone cards */}
                <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
                  
                  {/* Plant status summary circular gauge & operational parameters */}
                  <div style={{ display: 'grid', gridTemplateColumns: '1fr 1.8fr', gap: '1rem' }}>
                    
                    {/* 2. PLANT STATUS SUMMARY circular dial */}
                    <div className="hud-widget" style={{ display: 'flex', flexDirection: 'column', justifyContent: 'center', alignItems: 'center' }}>
                      <div className="hud-widget-title" style={{ width: '100%', marginBottom: '0.5rem' }}>PLANT STATE</div>
                      <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', padding: '0.2rem' }}>
                        <svg width="105" height="105" viewBox="0 0 120 120">
                          <circle cx="60" cy="60" r="48" fill="none" stroke="#1A1D24" strokeWidth="6" />
                          <circle cx="60" cy="60" r="48" fill="none" stroke="var(--accent-warning)" strokeWidth="6" strokeDasharray="301.6" strokeDashoffset={301.6 * (1 - 0.75)} strokeLinecap="round" transform="rotate(-90 60 60)" />
                          <text x="60" y="55" textAnchor="middle" fill="var(--accent-warning)" fontSize="11" fontWeight="bold" fontFamily="var(--font-mono)">WARNING</text>
                          <text x="60" y="72" textAnchor="middle" fill="var(--text-primary)" fontSize="16" fontWeight="bold" fontFamily="var(--font-mono)">96.2%</text>
                          <text x="60" y="85" textAnchor="middle" fill="var(--text-disabled)" fontSize="6.5" fontFamily="var(--font-mono)">HEALTH</text>
                        </svg>
                      </div>
                    </div>

                    {/* 3. OPERATIONAL METRICS parameters */}
                    <div className="hud-widget">
                      <div className="hud-widget-title">SCADA OPERATIONAL PARAMETERS</div>
                      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '0.4rem', marginTop: '0.4rem' }}>
                        {[
                          { label: 'Avg Temp', val: '48.2°C', state: 'normal' },
                          { label: 'Avg Pressure', val: '4.2 bar', state: 'normal' },
                          { label: 'Avg Gas Lvl', val: '0.12% LEL', state: 'normal' },
                          { label: 'Avg Vibration', val: '2.1 mm/s', state: 'normal' },
                          { label: 'Energy Cons', val: '412 kW', state: 'normal' },
                          { label: 'Sys Latency', val: '12ms', state: 'success' },
                          { label: 'Kafka Delay', val: '2ms', state: 'success' },
                          { label: 'DB Latency', val: '4ms', state: 'success' },
                          { label: 'Redis Latency', val: '1ms', state: 'success' }
                        ].map((m, i) => (
                          <div key={i} style={{ background: 'rgba(255,255,255,0.01)', border: '1px solid var(--border-color)', padding: '0.35rem', borderRadius: '2px' }}>
                            <div style={{ fontSize: '0.5rem', color: 'var(--text-disabled)', fontFamily: 'var(--font-mono)' }}>{m.label.toUpperCase()}</div>
                            <div style={{ fontSize: '0.75rem', fontWeight: 700, color: 'var(--text-primary)', marginTop: '0.15rem' }}>{m.val}</div>
                          </div>
                        ))}
                      </div>
                    </div>

                  </div>

                  {/* 4. GEOGRAPHIC ZONE SUMMARY cards */}
                  <div className="hud-widget">
                    <div className="hud-widget-title">GEOGRAPHIC ZONE OVERVIEW</div>
                    <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '0.75rem', marginTop: '0.5rem' }}>
                      {[
                        { id: 'Zone A', name: 'Sector A: Reaction Catalyst', workers: 4, machines: 6, sensors: 450, permits: 2, risk: 'NOMINAL', health: '99%', color: 'var(--accent-success)' },
                        { id: 'Zone B', name: 'Sector B: Compressors Rig', workers: 3, machines: 4, sensors: 320, permits: 1, risk: 'WARNING', health: '68%', color: 'var(--accent-warning)' },
                        { id: 'Zone C', name: 'Sector C: Reactor Tank core', workers: 5, machines: 2, sensors: 680, permits: 5, risk: 'CRITICAL', health: '21%', color: 'var(--accent-danger)' },
                        { id: 'Zone D', name: 'Sector D: Electrical Grid', workers: 2, machines: 0, sensors: 150, permits: 0, risk: 'NOMINAL', health: '100%', color: 'var(--accent-success)' }
                      ].map(z => (
                        <div key={z.id} style={{ border: `1px solid var(--border-color)`, background: 'rgba(255,255,255,0.01)', padding: '0.5rem', borderRadius: '2px', position: 'relative' }}>
                          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', borderBottom: '1px dashed var(--border-color)', paddingBottom: '0.25rem', marginBottom: '0.35rem' }}>
                            <strong style={{ fontSize: '0.7rem', color: 'var(--text-primary)' }}>{z.name}</strong>
                            <span style={{ fontSize: '0.55rem', padding: '0.05rem 0.25rem', fontFamily: 'var(--font-mono)', background: z.color + '22', color: z.color, border: `1px solid ${z.color}44` }}>{z.risk}</span>
                          </div>
                          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '0.2rem', fontSize: '0.6rem', color: 'var(--text-secondary)' }}>
                            <div>Workers: <span style={{ color: 'var(--text-primary)', fontWeight: 600 }}>{z.workers}</span></div>
                            <div>Machines: <span style={{ color: 'var(--text-primary)', fontWeight: 600 }}>{z.machines}</span></div>
                            <div>Sensors: <span style={{ color: 'var(--text-primary)', fontWeight: 600 }}>{z.sensors}</span></div>
                            <div>Permits: <span style={{ color: 'var(--text-primary)', fontWeight: 600 }}>{z.permits}</span></div>
                          </div>
                          <div style={{ display: 'flex', alignItems: 'center', gap: '0.4rem', marginTop: '0.4rem', fontSize: '0.55rem' }}>
                            <span>Health:</span>
                            <div style={{ flex: 1, height: '4px', background: 'var(--border-color)', borderRadius: '2px', overflow: 'hidden' }}>
                              <div style={{ width: z.health, height: '100%', background: z.color }} />
                            </div>
                            <span style={{ color: z.color, fontWeight: 'bold' }}>{z.health}</span>
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>

                </div>

                {/* RIGHT COLUMN: AI Summary, Timeline, Quick Actions */}
                <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
                  
                  {/* 7. QUICK ACTIONS Panel */}
                  <div className="hud-widget">
                    <div className="hud-widget-title">COMMAND QUICK ACTIONS</div>
                    <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '0.4rem', marginTop: '0.4rem' }}>
                      <button className="btn-industrial" style={{ borderColor: 'var(--accent-danger)', color: 'var(--accent-danger)' }} onClick={() => window.alert('EMERGENCY SHUTDOWN ARM SEQUENCE ENGAGED')}>Emergency Shutdown</button>
                      <button className="btn-industrial" onClick={() => window.alert('Generating compliance reports...')}>Generate Report</button>
                      <button className="btn-industrial" onClick={() => window.alert('Exporting PDF audit log...')}>Export PDF</button>
                      <button className="btn-industrial" onClick={() => setActiveTab('investigate')}>Incident Investigation</button>
                      <button className="btn-industrial" onClick={() => setActiveTab('twin')}>Open Digital Twin</button>
                      <button className="btn-industrial" onClick={() => setActiveTab('predictions')}>Safety Intelligence</button>
                    </div>
                  </div>

                  {/* 5. AI SUMMARY PANEL */}
                  <div className="hud-widget" style={{ borderLeft: '2px solid var(--accent-ai)', background: 'rgba(0,124,255,0.01)' }}>
                    <div className="hud-widget-title" style={{ color: 'var(--accent-ai)' }}>AI SAFETY INTELLIGENCE REPORT</div>
                    <div style={{ display: 'flex', flexDirection: 'column', gap: '0.35rem', fontSize: '0.65rem', marginTop: '0.4rem' }}>
                      <div className="telemetry-row"><span className="telemetry-label">Highest Risk Asset</span><span className="telemetry-value text-danger" style={{ fontWeight: 600 }}>TANK-04 (Vessel)</span></div>
                      <div className="telemetry-row"><span className="telemetry-label">Highest Risk Zone</span><span className="telemetry-value text-danger">Zone C - Tank-04</span></div>
                      <div className="telemetry-row"><span className="telemetry-label">Next Action</span><span className="telemetry-value text-warning">Suspend Hot Work Permit PTW-804</span></div>
                      <div className="telemetry-row"><span className="telemetry-label">Most Likely Event</span><span className="telemetry-value">Thermal reactor runaway</span></div>
                      <div className="telemetry-row"><span className="telemetry-label">Est. Time to Failure</span><span className="telemetry-value text-danger">180 Hours</span></div>
                      <div className="telemetry-row"><span className="telemetry-label">Prediction Confidence</span><span className="telemetry-value text-ai" style={{ fontWeight: 600 }}>94.2%</span></div>
                    </div>
                  </div>

                  {/* 6. EXECUTIVE TIMELINE */}
                  <div className="hud-widget" style={{ flex: 1, display: 'flex', flexDirection: 'column' }}>
                    <div className="hud-widget-title">EXECUTIVE CHRONOLOGY</div>
                    <div style={{ display: 'flex', flexDirection: 'column', gap: '0.4rem', marginTop: '0.4rem', overflowY: 'auto', maxHeight: '180px' }}>
                      {[
                        { time: '08:24:02 UTC', type: 'ALARM', desc: 'Critical thermal deviation on TANK-04 (+12.4°C).' },
                        { time: '08:19:11 UTC', type: 'PERMIT', desc: 'Hot Work permit #804 issued for Reactor Deck.' },
                        { time: '07:45:00 UTC', type: 'MAINT', desc: 'Compressor Rig-12 shaft lubrication scheduled.' },
                        { time: '07:15:30 UTC', type: 'INSPECT', desc: 'Area C structural integrity validation completed.' },
                        { time: '07:02:11 UTC', type: 'AI PRED', desc: 'Compound thermal anomaly match detected (Visakhapatnam Case).' }
                      ].map((t, idx) => (
                        <div key={idx} style={{ borderBottom: '1px dashed var(--border-color)', paddingBottom: '0.35rem', fontSize: '0.65rem' }}>
                          <div style={{ display: 'flex', justifyContent: 'space-between', fontFamily: 'var(--font-mono)', fontSize: '0.55rem', color: 'var(--text-disabled)', marginBottom: '0.1rem' }}>
                            <span>{t.time}</span>
                            <span className="text-ai">{t.type}</span>
                          </div>
                          <p style={{ color: 'var(--text-primary)', margin: 0, lineHeight: '1.2' }}>{t.desc}</p>
                        </div>
                      ))}
                    </div>
                  </div>

                </div>

              </div>

            </div>
          )}

          {/* TAB PANEL 2: DIGITAL TWIN INTEGRATED INSPECTION WORKSPACE */}
          {activeTab === 'twin' && (
            <div className="twin-workspace-container">
              
              {/* Left Side Hierarchy Explorer */}
              <div className="hud-widget twin-left-panel">
                <div style={{ flex: 1 }}>
                  <div className="hud-widget-title" style={{ marginBottom: '0.75rem' }}>Hierarchy Explorer</div>
                  
                  {loading ? (
                    <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem', padding: '0.5rem' }}>
                      {[1, 2, 3, 4, 5].map(idx => (
                        <div key={idx} className="skeleton-loader" style={{ height: '24px' }} />
                      ))}
                    </div>
                  ) : (
                    <>
                      {/* Zones group */}
                      <div style={{ marginBottom: '1rem' }}>
                        <div style={{ fontSize: '0.65rem', fontFamily: 'var(--font-mono)', color: 'var(--text-secondary)', marginBottom: '0.35rem', borderBottom: '1px solid var(--border-color)', paddingBottom: '0.2rem' }}>LOGICAL ZONES</div>
                        <div style={{ display: 'flex', flexDirection: 'column', gap: '0.25rem' }}>
                          {[
                            { id: 'Zone A - Catalyst', label: 'Sector A: Reaction Catalyst' },
                            { id: 'Zone B - Rig-12', label: 'Sector B: Compressors Rig' },
                            { id: 'Zone C - Tank-04', label: 'Sector C: Reactor Tank core' }
                          ].map(z => (
                            <button 
                              key={z.id} 
                              className={`sidebar-nav-btn ${selectedContext?.id === z.id ? 'active' : ''}`}
                              style={{ padding: '0.35rem 0.5rem', fontSize: '0.7rem' }}
                              onClick={() => handleSelectContext('zone', z.id, {})}
                            >
                              <span>■</span> {z.label}
                            </button>
                          ))}
                        </div>
                      </div>

                      {/* Tanks group */}
                      <div style={{ marginBottom: '1rem' }}>
                        <div style={{ fontSize: '0.65rem', fontFamily: 'var(--font-mono)', color: 'var(--text-secondary)', marginBottom: '0.35rem', borderBottom: '1px solid var(--border-color)', paddingBottom: '0.2rem' }}>TANKS</div>
                        <div style={{ display: 'flex', flexDirection: 'column', gap: '0.25rem' }}>
                          {twinHierarchy.tanks.map(t => (
                            <button 
                              key={t.id} 
                              className={`sidebar-nav-btn ${selectedContext?.id === t.id ? 'active' : ''}`}
                              style={{ padding: '0.35rem 0.5rem', fontSize: '0.7rem' }}
                              onClick={() => handleSelectContext('machine', t.id, t)}
                            >
                              <span className={t.status === 'CRITICAL' ? 'text-danger' : 'text-primary'}>■</span> {t.id}
                            </button>
                          ))}
                        </div>
                      </div>

                      {/* Pumps group */}
                      <div style={{ marginBottom: '1rem' }}>
                        <div style={{ fontSize: '0.65rem', fontFamily: 'var(--font-mono)', color: 'var(--text-secondary)', marginBottom: '0.35rem', borderBottom: '1px solid var(--border-color)', paddingBottom: '0.2rem' }}>PUMPS</div>
                        <div style={{ display: 'flex', flexDirection: 'column', gap: '0.25rem' }}>
                          {twinHierarchy.pumps.map(p => (
                            <button 
                              key={p.id} 
                              className={`sidebar-nav-btn ${selectedContext?.id === p.id ? 'active' : ''}`}
                              style={{ padding: '0.35rem 0.5rem', fontSize: '0.7rem' }}
                              onClick={() => handleSelectContext('machine', p.id, p)}
                            >
                              <span className={p.status === 'WARNING' || p.status === 'DEGRADED' ? 'text-warning' : 'text-primary'}>■</span> {p.id}
                            </button>
                          ))}
                        </div>
                      </div>

                      {/* Valves group */}
                      <div>
                        <div style={{ fontSize: '0.65rem', fontFamily: 'var(--font-mono)', color: 'var(--text-secondary)', marginBottom: '0.35rem', borderBottom: '1px solid var(--border-color)', paddingBottom: '0.2rem' }}>VALVES</div>
                        <div style={{ display: 'flex', flexDirection: 'column', gap: '0.25rem' }}>
                          {twinHierarchy.valves.map(v => (
                            <button 
                              key={v.id} 
                              className={`sidebar-nav-btn ${selectedContext?.id === v.id ? 'active' : ''}`}
                              style={{ padding: '0.35rem 0.5rem', fontSize: '0.7rem' }}
                              onClick={() => handleSelectContext('machine', v.id, v)}
                            >
                              <span className={v.status === 'WARNING' ? 'text-warning' : 'text-primary'}>■</span> {v.id}
                            </button>
                          ))}
                        </div>
                      </div>
                    </>
                  )}

                </div>
              </div>

              {/* Center Viewport Area */}
              <div className="twin-center-viewport">
                
                <div className="twin-viewport-placeholder">
                  <div style={{ position: 'absolute', top: 0, left: 0, width: '100%', height: '100%', backgroundImage: 'radial-gradient(rgba(0,124,255,0.02) 1.5px, transparent 1.5px)', backgroundSize: '16px 16px', pointerEvents: 'none' }} />
                  
                  <div style={{ textAlign: 'center', zIndex: 1, pointerEvents: 'none', background: 'rgba(8, 9, 11, 0.85)', padding: '1rem', border: '1px solid var(--border-color)', borderRadius: '2px', maxWidth: '340px' }}>
                    <div className="text-ai" style={{ fontFamily: 'var(--font-mono)', fontSize: '0.75rem', fontWeight: 600, letterSpacing: '0.1em' }}>3D INTERACTION ACTIVE</div>
                    <p style={{ fontSize: '0.7rem', color: 'var(--text-secondary)', marginTop: '0.5rem', lineHeight: '1.4' }}>
                      Drag mouse outside panels to orbit, scroll to zoom, or select components from the Hierarchy Explorer tree.
                    </p>
                  </div>

                  <div className="twin-camera-controls-hud">
                    <button className="btn-industrial" style={{ padding: '0.25rem 0.5rem', fontSize: '0.65rem' }} onClick={() => handleCameraOp('Zoom In')}>Zoom +</button>
                    <button className="btn-industrial" style={{ padding: '0.25rem 0.5rem', fontSize: '0.65rem' }} onClick={() => handleCameraOp('Zoom Out')}>Zoom -</button>
                    <button className="btn-industrial" style={{ padding: '0.25rem 0.5rem', fontSize: '0.65rem' }} onClick={() => handleCameraOp('Orbit Left')}>Rotate L</button>
                    <button className="btn-industrial" style={{ padding: '0.25rem 0.5rem', fontSize: '0.65rem' }} onClick={() => handleCameraOp('Orbit Right')}>Rotate R</button>
                    <button className="btn-industrial" style={{ padding: '0.25rem 0.5rem', fontSize: '0.65rem', borderColor: 'var(--accent-ai)' }} onClick={() => handleCameraOp('Camera Reset')}>Reset Camera</button>
                  </div>
                </div>

                {/* Bottom Event Log */}
                <div className="twin-bottom-log">
                  <div className="hud-widget-title" style={{ paddingBottom: '0.2rem', marginBottom: '0.4rem', fontSize: '0.65rem', border: 'none' }}>
                    <span>Active Synchronization Logs</span>
                  </div>
                  <div style={{ display: 'flex', flexDirection: 'column', gap: '0.2rem' }}>
                    {syncLogs.map((log) => (
                      <div key={log.id} style={{ color: log.type === 'warning' ? 'var(--accent-warning)' : log.type === 'ai' ? 'var(--accent-ai)' : log.type === 'success' ? 'var(--accent-success)' : 'var(--text-secondary)' }}>
                        {log.text}
                      </div>
                    ))}
                  </div>
                </div>

              </div>

              {/* Right Side Contextual side panel */}
              <div className="hud-widget twin-right-inspector" style={{ background: 'rgba(12, 14, 18, 0.92)' }}>
                <div className="hud-widget-title" style={{ paddingBottom: '0.4rem', marginBottom: '0.6rem' }}>
                  <span>Digital Twin Context</span>
                </div>
                {renderContextInspector()}
              </div>

            </div>
          )}

          {/* TAB PANEL 3: LIVE SENSOR GRID */}
          {activeTab === 'sensors' && (
            <div className="industrial-card" style={{ flex: 1, display: 'flex', flexDirection: 'column', overflow: 'hidden' }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1.25rem', gap: '1rem', flexWrap: 'wrap' }}>
                <div className="hud-widget-title" style={{ width: 'auto', border: 'none', margin: 0, padding: 0 }}>
                  <span>SCADA TELEMETRY NETWORK STREAM</span>
                </div>
                
                <div style={{ display: 'flex', gap: '1rem', alignItems: 'center' }}>
                  <select 
                    className="sensors-table-search" 
                    style={{ width: '150px' }}
                    value={statusFilter}
                    onChange={(e) => setStatusFilter(e.target.value)}
                  >
                    <option value="ALL">ALL STATUSES</option>
                    <option value="NOMINAL">NOMINAL</option>
                    <option value="WARNING">WARNING</option>
                    <option value="CRITICAL">CRITICAL</option>
                  </select>
                  
                  <input 
                    type="text" 
                    placeholder="Search sensor or location..." 
                    className="sensors-table-search"
                    value={search}
                    onChange={(e) => setSearch(e.target.value)}
                  />
                </div>
              </div>

              <div className="sensors-table-container" style={{ flex: 1 }}>
                <table className="sensors-table">
                  <thead>
                    <tr>
                      <th style={{ cursor: 'pointer' }} onClick={() => handleSort('id')}>Sensor ID {sortCol === 'id' && (sortAsc ? '▲' : '▼')}</th>
                      <th style={{ cursor: 'pointer' }} onClick={() => handleSort('location')}>Location {sortCol === 'location' && (sortAsc ? '▲' : '▼')}</th>
                      <th style={{ cursor: 'pointer' }} onClick={() => handleSort('type')}>Type {sortCol === 'type' && (sortAsc ? '▲' : '▼')}</th>
                      <th style={{ cursor: 'pointer' }} onClick={() => handleSort('val')}>Telemetry Reading {sortCol === 'val' && (sortAsc ? '▲' : '▼')}</th>
                      <th>Trend</th>
                      <th style={{ cursor: 'pointer' }} onClick={() => handleSort('health')}>Health {sortCol === 'health' && (sortAsc ? '▲' : '▼')}</th>
                      <th>Status</th>
                    </tr>
                  </thead>
                  <tbody>
                    {loading && backendStatus === 'Connected' ? (
                      [1, 2, 3, 4, 5, 6].map(idx => (
                        <tr key={idx}>
                          <td colSpan="7"><div className="skeleton-loader" style={{ height: '18px' }} /></td>
                        </tr>
                      ))
                    ) : (
                      filteredSensors.map((s) => (
                        <tr 
                          key={s.id} 
                          onClick={() => handleSelectContext('sensor', s.id, s)}
                          style={{ cursor: 'pointer', backgroundColor: selectedContext?.id === s.id ? 'rgba(0,124,255,0.05)' : 'transparent' }}
                        >
                          <td style={{ color: 'var(--text-primary)', fontWeight: 600 }}>{s.id}</td>
                          <td>{s.location}</td>
                          <td className="text-secondary">{s.type}</td>
                          <td>{s.val} {s.unit}</td>
                          <td className={s.trend === 'UP' ? 'text-danger' : s.trend === 'DOWN' ? 'text-success' : 'text-secondary'}>
                            {s.trend}
                          </td>
                          <td>{s.health}%</td>
                          <td>
                            <span className={`badge-status ${s.status === 'CRITICAL' ? 'danger' : s.status === 'WARNING' || s.status === 'DEGRADED' ? 'warning' : ''}`} style={{ fontSize: '0.6rem', padding: '0.15rem 0.4rem' }}>
                              {s.status}
                            </span>
                          </td>
                        </tr>
                      ))
                    )}
                  </tbody>
                </table>
              </div>
            </div>
          )}

          {/* TAB PANEL 4: SAFETY INTELLIGENCE WORKSPACE */}
          {activeTab === 'predictions' && (
            <div style={{ display: 'grid', gridTemplateColumns: '240px 1fr', gap: '1.25rem', height: '100%', overflow: 'hidden' }}>
              
              {/* Left Column: List of risks */}
              <div className="hud-widget" style={{ overflowY: 'auto', display: 'flex', flexDirection: 'column', gap: '0.75rem', background: 'rgba(12, 14, 18, 0.85)' }}>
                <div className="hud-widget-title">Active Threat Index</div>
                
                {loading && backendStatus === 'Connected' ? (
                  [1, 2, 3].map(idx => (
                    <div key={idx} className="skeleton-loader" style={{ height: '50px' }} />
                  ))
                ) : (
                  risks.map((r) => (
                    <button 
                      key={r.id} 
                      className={`sidebar-nav-btn ${selectedContext?.id === r.id ? 'active' : ''}`}
                      style={{ padding: '0.5rem 0.75rem', display: 'flex', flexDirection: 'column', alignItems: 'flex-start', gap: '0.25rem' }}
                      onClick={() => handleSelectContext('risk', r.id, r)}
                    >
                      <div style={{ display: 'flex', justifyContent: 'space-between', width: '100%', alignItems: 'center' }}>
                        <span style={{ fontWeight: 600, fontSize: '0.75rem' }}>{r.id}</span>
                        <span className={`badge-status ${r.risk_level === 'CRITICAL' ? 'danger' : 'warning'}`} style={{ fontSize: '0.55rem', padding: '0.05rem 0.25rem' }}>
                          {r.risk_level}
                        </span>
                      </div>
                      <div style={{ fontSize: '0.65rem', color: 'var(--text-secondary)' }}>{r.type}</div>
                    </button>
                  ))
                )}
              </div>

              {/* Right Column: Reasoning & Explanation Panels */}
              {/* Right Column: Reasoning & Explanation Panels */}
              <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem', overflowY: 'auto', paddingRight: '0.25rem' }}>
                
                {selectedContext && selectedContext.type === 'risk' ? (() => {
                  const explanation = FALLBACK_KNOWLEDGE_EXPLANATION[selectedContext.id] || FALLBACK_KNOWLEDGE_EXPLANATION['RSK-104'];
                  return (
                    <>
                      {/* SECTION 2: Reasoning Pipeline Flowchart */}
                      <div className="hud-widget">
                        <div className="hud-widget-title" style={{ border: 'none', marginBottom: '0.25rem' }}>REASONING PIPELINE STEPS</div>
                        <div className="pipeline-container">
                          {[
                            { id: 1, label: 'Sensor Ingest' },
                            { id: 2, label: 'Risk Correlate' },
                            { id: 3, label: 'Knowledge Fetch' },
                            { id: 4, label: 'Pattern Match' },
                            { id: 5, label: 'Compliance Audit' },
                            { id: 6, label: 'Response Engine' }
                          ].map((step, idx) => {
                            const activeStage = selectedContext.data?.pipeline_stage || 6;
                            const isCompleted = step.id < activeStage;
                            const isActive = step.id === activeStage;
                            return (
                              <React.Fragment key={step.id}>
                                <div className={`pipeline-step ${isCompleted ? 'completed' : isActive ? 'active' : 'pending'}`}>
                                  <span>{step.label}</span>
                                  <span style={{ fontSize: '0.5rem', marginTop: '0.15rem' }}>
                                    {isCompleted ? '● READY' : isActive ? '▲ ACTIVE' : '○ STANDBY'}
                                  </span>
                                </div>
                                {idx < 5 && <span className="pipeline-arrow">&gt;</span>}
                              </React.Fragment>
                            )
                          })}
                        </div>
                      </div>

                      {/* EXECUTIVE SAFETY INTELLIGENCE CARD */}
                      <div className="hud-widget" style={{ borderLeft: `3px solid ${explanation.summary.severity === 'CRITICAL' ? 'var(--accent-danger)' : 'var(--accent-warning)'}` }}>
                        <div className="hud-widget-title">
                          <span>EXECUTIVE SAFETY INTELLIGENCE CARD</span>
                          <button 
                            className="btn-industrial" 
                            style={{ padding: '0.25rem 0.5rem', fontSize: '0.65rem', borderColor: 'var(--accent-ai)' }}
                            onClick={() => handleOpenInvestigation('risk', selectedContext.id, selectedContext.data)}
                          >
                            Open Workspace Investigation
                          </button>
                        </div>
                        <div style={{ display: 'grid', gridTemplateColumns: '1.5fr 1fr', gap: '1.25rem', margin: '0.5rem 0', fontSize: '0.75rem' }}>
                          <div>
                            <div className="telemetry-row"><span className="telemetry-label">Threat ID</span><span className="telemetry-value text-primary" style={{ fontFamily: 'var(--font-mono)' }}>{explanation.summary.risk_id}</span></div>
                            <div className="telemetry-row"><span className="telemetry-label">Classification</span><span className="telemetry-value text-primary">{explanation.summary.type}</span></div>
                            <div className="telemetry-row"><span className="telemetry-label">Assigned Zone</span><span className="telemetry-value">{explanation.summary.zone}</span></div>
                            <div className="telemetry-row"><span className="telemetry-label">Affected Equipment</span><span className="telemetry-value">{explanation.summary.equipment}</span></div>
                          </div>

                          <div>
                            <div className="telemetry-row"><span className="telemetry-label">Severity Level</span><span className={explanation.summary.severity === 'CRITICAL' ? 'text-danger' : 'text-warning'} style={{ fontWeight: 600 }}>{explanation.summary.severity}</span></div>
                            <div className="telemetry-row"><span className="telemetry-label">Engine Confidence</span><span className="telemetry-value text-ai" style={{ fontWeight: 600 }}>{explanation.summary.confidence}</span></div>
                            <div className="telemetry-row"><span className="telemetry-label">Operating Status</span><span className="telemetry-value text-warning">{explanation.summary.status}</span></div>
                          </div>
                        </div>
                      </div>

                      {/* SUB-COLUMN SPLIT GRID */}
                      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1.1fr', gap: '1rem' }}>
                        
                        {/* LEFT COLUMN: Root Cause Chain & Pattern Matcher */}
                        <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
                          
                          {/* Root Cause Chain */}
                          <div className="hud-widget">
                            <div className="hud-widget-title">Visual Root Cause Chain</div>
                            <div style={{ display: 'flex', flexDirection: 'column', gap: '0.4rem', padding: '0.25rem 0' }}>
                              {explanation.root_cause_chain.map((step, idx) => (
                                <div key={idx} style={{ display: 'flex', flexDirection: 'column', alignItems: 'center' }}>
                                  <div className="hud-widget" style={{ width: '100%', padding: '0.4rem 0.6rem', background: 'rgba(255,255,255,0.01)', border: '1px solid var(--border-color)', borderRadius: '2px', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                                    <div>
                                      <div style={{ fontWeight: 600, color: 'var(--text-primary)', fontSize: '0.7rem' }}>{step.label}</div>
                                      <div style={{ fontSize: '0.6rem', color: 'var(--text-secondary)' }}>{step.desc}</div>
                                    </div>
                                    <span className="text-ai" style={{ fontSize: '0.55rem', fontFamily: 'var(--font-mono)' }}>Verified</span>
                                  </div>
                                  {idx < explanation.root_cause_chain.length - 1 && (
                                    <div style={{ color: 'var(--text-disabled)', fontSize: '0.65rem', margin: '0.1rem 0' }}>▼</div>
                                  )}
                                </div>
                              ))}
                            </div>
                          </div>

                          {/* Pattern Matcher */}
                          <div className="hud-widget">
                            <div className="hud-widget-title">Pattern Matcher Similarity: {explanation.pattern_matcher.similarity}</div>
                            <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem', fontSize: '0.7rem' }}>
                              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '0.75rem' }}>
                                <div>
                                  <div style={{ color: 'var(--accent-ai)', fontWeight: 600, borderBottom: '1px solid var(--border-color)', paddingBottom: '0.2rem', marginBottom: '0.35rem' }}>CURRENT Telemetry</div>
                                  {explanation.pattern_matcher.current.map((c, i) => (
                                    <div key={i} className="telemetry-row">
                                      <span className="telemetry-label" style={{ fontSize: '0.65rem' }}>{c.key}</span>
                                      <span className="telemetry-value text-primary" style={{ fontSize: '0.65rem' }}>{c.val}</span>
                                    </div>
                                  ))}
                                </div>
                                <div>
                                  <div style={{ color: 'var(--text-secondary)', fontWeight: 600, borderBottom: '1px solid var(--border-color)', paddingBottom: '0.2rem', marginBottom: '0.35rem' }}>Matched Model Pattern</div>
                                  {explanation.pattern_matcher.historical_pattern.map((h, i) => (
                                    <div key={i} className="telemetry-row">
                                      <span className="telemetry-label" style={{ fontSize: '0.65rem' }}>{h.key}</span>
                                      <span className="telemetry-value" style={{ fontSize: '0.65rem' }}>{h.val}</span>
                                    </div>
                                  ))}
                                </div>
                              </div>
                              <div style={{ borderTop: '1px dashed var(--border-color)', paddingTop: '0.5rem', display: 'flex', alignItems: 'center', gap: '1rem' }}>
                                <span style={{ fontSize: '0.65rem', color: 'var(--text-secondary)' }}>Similarity score:</span>
                                <div style={{ flex: 1, height: '6px', background: 'var(--border-color)', borderRadius: '3px', overflow: 'hidden' }}>
                                  <div style={{ width: explanation.pattern_matcher.similarity, height: '100%', background: 'var(--accent-ai)' }} />
                                </div>
                                <span className="text-ai" style={{ fontWeight: 700 }}>{explanation.pattern_matcher.similarity}</span>
                              </div>
                            </div>
                          </div>

                        </div>

                        {/* RIGHT COLUMN: Compliance Engine & Historical Incidents */}
                        <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
                          
                          {/* Compliance Engine */}
                          <div className="hud-widget">
                            <div className="hud-widget-title">Compliance Engine Audits</div>
                            <div style={{ display: 'flex', flexDirection: 'column', gap: '0.4rem', fontSize: '0.7rem' }}>
                              {explanation.compliance.map((c, i) => (
                                <div key={i} style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', background: 'rgba(255,255,255,0.01)', border: '1px solid var(--border-color)', padding: '0.4rem 0.6rem', borderRadius: '2px' }}>
                                  <div>
                                    <div style={{ fontWeight: 600, color: 'var(--text-primary)' }}>{c.standard}</div>
                                    <div style={{ fontSize: '0.65rem', color: 'var(--text-secondary)' }}>{c.rule}</div>
                                    <div style={{ fontSize: '0.6rem', color: 'var(--accent-warning)', marginTop: '0.15rem' }}>{c.reason}</div>
                                  </div>
                                  <span className={`badge-status ${c.status === 'FAIL' ? 'danger' : 'success'}`} style={{ fontSize: '0.55rem', padding: '0.1rem 0.35rem' }}>
                                    {c.status}
                                  </span>
                                </div>
                              ))}
                            </div>
                          </div>

                          {/* Historical Incidents */}
                          <div className="hud-widget">
                            <div className="hud-widget-title">Historical Similarity Cases</div>
                            <div style={{ display: 'flex', flexDirection: 'column', gap: '0.4rem', fontSize: '0.7rem' }}>
                              {explanation.historical_incidents.map((inc) => {
                                const isExpanded = !!expandedIncidents[inc.name];
                                return (
                                  <div key={inc.name} style={{ background: 'rgba(255,255,255,0.01)', border: '1px solid var(--border-color)', padding: '0.45rem', borderRadius: '2px' }}>
                                    <div style={{ display: 'flex', justifyContent: 'space-between', fontWeight: 600 }}>
                                      <span>{inc.name} ({inc.year})</span>
                                      <span className="text-ai">{inc.similarity} Match</span>
                                    </div>
                                    <div style={{ fontSize: '0.65rem', color: 'var(--text-secondary)', marginTop: '0.15rem' }}>Outcome: {inc.outcome}</div>
                                    
                                    <button 
                                      style={{ background: 'none', border: 'none', color: 'var(--accent-ai)', cursor: 'pointer', fontSize: '0.65rem', padding: 0, marginTop: '0.3rem' }}
                                      onClick={() => setExpandedIncidents(prev => ({ ...prev, [inc.name]: !isExpanded }))}
                                    >
                                      {isExpanded ? '[-] Collapse Lessons' : '[+] Expand Lessons'}
                                    </button>

                                    {isExpanded && (
                                      <div style={{ borderTop: '1px dashed var(--border-color)', paddingTop: '0.4rem', marginTop: '0.4rem', fontSize: '0.65rem', color: 'var(--text-disabled)' }}>
                                        <div><strong>Details:</strong> {inc.details}</div>
                                        <div style={{ marginTop: '0.2rem' }}><strong>Lessons Learned:</strong> {inc.lessons}</div>
                                      </div>
                                    )}
                                  </div>
                                )
                              })}
                            </div>
                          </div>

                        </div>

                      </div>

                      {/* BOTTOM ROW: Recommendation & Supporting Documents */}
                      <div style={{ display: 'flex', gap: '1rem' }}>
                        
                        {/* Recommendations */}
                        <div className="hud-widget" style={{ flex: 1 }}>
                          <div className="hud-widget-title">Recommendation Engine (Ranked Priority)</div>
                          <div style={{ display: 'flex', flexDirection: 'column', gap: '0.4rem', fontSize: '0.7rem' }}>
                            {explanation.recommendations.map((rec) => (
                              <div key={rec.priority} style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', background: 'rgba(16,185,129,0.01)', border: '1px solid rgba(16,185,129,0.2)', padding: '0.4rem 0.6rem', borderRadius: '2px' }}>
                                <div>
                                  <span style={{ fontWeight: 700, marginRight: '0.5rem', color: 'var(--accent-success)' }}>P{rec.priority}</span>
                                  <span style={{ color: 'var(--text-primary)' }}>{rec.action}</span>
                                </div>
                                <div style={{ display: 'flex', gap: '0.75rem', alignItems: 'center' }}>
                                  <span style={{ fontSize: '0.65rem' }}>Reduction: <strong className="text-primary">{rec.reduction}</strong></span>
                                  <span className="badge-status" style={{ fontSize: '0.55rem', padding: '0.05rem 0.25rem' }}>{rec.status}</span>
                                </div>
                              </div>
                            ))}
                          </div>
                        </div>

                        {/* Supporting Documents */}
                        <div className="hud-widget" style={{ width: '220px' }}>
                          <div className="hud-widget-title">Supporting Documents</div>
                          <div style={{ display: 'flex', flexDirection: 'column', gap: '0.4rem', fontSize: '0.65rem' }}>
                            {explanation.supporting_documents.map((doc) => (
                              <div key={doc.doc_id} style={{ border: '1px solid var(--border-color)', background: 'rgba(0,0,0,0.1)', padding: '0.4rem 0.6rem', borderRadius: '2px', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                                <div>
                                  <div style={{ fontWeight: 600, color: 'var(--text-primary)' }}>{doc.title}</div>
                                  <div style={{ color: 'var(--text-secondary)', fontSize: '0.55rem' }}>ID: {doc.doc_id}</div>
                                </div>
                                <span style={{ fontSize: '0.55rem', fontFamily: 'var(--font-mono)', color: 'var(--text-disabled)' }}>{doc.type}</span>
                              </div>
                            ))}
                          </div>
                        </div>

                      </div>

                    </>
                  );
                })() : (
                  <div className="hud-widget" style={{ flex: 1, display: 'flex', justifyContent: 'center', alignItems: 'center', minHeight: '300px' }}>
                    <p style={{ fontSize: '0.8rem', color: 'var(--text-secondary)', fontFamily: 'var(--font-mono)' }}>
                      SELECT A THREAT FROM THE ACTIVE INDEX TO QUERY COGNITIVE REASONING TRACES.
                    </p>
                  </div>
                )}

              </div>

            </div>
          )}

          {/* TAB PANEL 5: RISK CHRONOLOGICAL TIMELINE */}
          {activeTab === 'timeline' && (
            <div className="industrial-card" style={{ flex: 1, display: 'flex', flexDirection: 'column', overflow: 'hidden' }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1.25rem', gap: '1rem', flexWrap: 'wrap' }}>
                <div className="hud-widget-title" style={{ width: 'auto', border: 'none', margin: 0, padding: 0 }}>
                  <span>RISK TIMELINE EVENT JOURNAL</span>
                </div>
                
                <div style={{ display: 'flex', gap: '0.5rem', pointerEvents: 'auto' }}>
                  {[
                    { id: 'ALL', label: 'ALL EVENTS' },
                    { id: 'CRITICAL', label: 'CRITICAL' },
                    { id: 'WARNING', label: 'WARNINGS' },
                    { id: 'NOMINAL', label: 'NOMINAL' }
                  ].map(f => (
                    <button 
                      key={f.id} 
                      className="btn-industrial"
                      style={{ padding: '0.35rem 0.65rem', fontSize: '0.65rem', borderColor: timelineFilter === f.id ? 'var(--border-active)' : 'var(--border-color)', background: timelineFilter === f.id ? 'rgba(0,124,255,0.08)' : 'var(--surface-color)' }}
                      onClick={() => setTimelineFilter(f.id)}
                    >
                      {f.label}
                    </button>
                  ))}
                </div>
              </div>

              <div style={{ flex: 1, overflowY: 'auto', paddingRight: '0.25rem' }}>
                
                {loading && backendStatus === 'Connected' ? (
                  <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem', padding: '1rem' }}>
                    {[1, 2].map(idx => (
                      <div key={idx} className="skeleton-loader" style={{ height: '70px' }} />
                    ))}
                  </div>
                ) : (
                  <>
                    {/* UPCOMING PREDICTED EVENTS */}
                    {filteredTimelineEvents.some(e => e.category === 'predicted') && (
                      <div style={{ marginBottom: '1.5rem' }}>
                        <div style={{ fontSize: '0.65rem', fontFamily: 'var(--font-mono)', color: 'var(--accent-ai)', fontWeight: 600, letterSpacing: '0.1em', marginBottom: '0.75rem', borderBottom: '1px solid var(--border-color)', paddingBottom: '0.25rem' }}>
                          &gt;&gt; ACTIVE PREDICTIVE VECTORS
                        </div>
                        <div className="timeline-flow">
                          {filteredTimelineEvents.filter(e => e.category === 'predicted').map((event) => (
                            <div 
                              key={event.id} 
                              className="timeline-node ai"
                              onMouseEnter={() => setHoveredTimelineId(event.id)}
                              onMouseLeave={() => setHoveredTimelineId(null)}
                            >
                              <div className="timeline-dot" />
                              <div 
                                className="hud-widget" 
                                style={{ padding: '0.8rem 1.2rem', cursor: 'pointer', borderColor: hoveredTimelineId === event.id ? 'var(--border-active)' : 'var(--border-color)' }}
                                onClick={() => handleOpenInvestigation('risk', 'RSK-104')}
                              >
                                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.25rem' }}>
                                  <span style={{ fontSize: '0.85rem', fontWeight: 600, color: 'var(--accent-ai)' }}>{event.title}</span>
                                  <span style={{ fontFamily: 'var(--font-mono)', fontSize: '0.7rem', color: 'var(--accent-ai)' }}>{event.time}</span>
                                </div>
                                <div style={{ fontSize: '0.7rem', fontFamily: 'var(--font-mono)', color: 'var(--text-secondary)', marginBottom: '0.25rem' }}>
                                  ZONE: {event.zone} | CONFIDENCE: {event.conf}
                                </div>
                                <p style={{ fontSize: '0.75rem', color: 'var(--text-primary)', lineHeight: '1.4' }}>
                                  {event.text}
                                </p>
                              </div>
                            </div>
                          ))}
                        </div>
                      </div>
                    )}

                    <div style={{ display: 'flex', alignItems: 'center', gap: '1rem', margin: '1.5rem 0', fontFamily: 'var(--font-mono)', fontSize: '0.65rem', color: 'var(--text-disabled)' }}>
                      <hr style={{ flex: 1, borderColor: 'var(--border-color)', borderStyle: 'dashed' }} />
                      <span>SYS_TIME TIMEPOINT: {liveTime.toLocaleTimeString()} UTC</span>
                      <hr style={{ flex: 1, borderColor: 'var(--border-color)', borderStyle: 'dashed' }} />
                    </div>

                    {/* PAST COMPLETED EVENTS */}
                    {filteredTimelineEvents.some(e => e.category === 'past') && (
                      <div>
                        <div style={{ fontSize: '0.65rem', fontFamily: 'var(--font-mono)', color: 'var(--text-secondary)', fontWeight: 600, letterSpacing: '0.1em', marginBottom: '0.75rem', borderBottom: '1px solid var(--border-color)', paddingBottom: '0.25rem' }}>
                          &gt;&gt; INCIDENT LOG JOURNAL
                        </div>
                        <div className="timeline-flow">
                          {filteredTimelineEvents.filter(e => e.category === 'past').map((event) => (
                            <div 
                              key={event.id} 
                              className={`timeline-node ${event.risk === 'CRITICAL' ? 'danger' : 'warning'}`}
                              onMouseEnter={() => setHoveredTimelineId(event.id)}
                              onMouseLeave={() => setHoveredTimelineId(null)}
                            >
                              <div className="timeline-dot" />
                              <div className="hud-widget" style={{ padding: '0.8rem 1.2rem', cursor: 'pointer', borderColor: hoveredTimelineId === event.id ? 'var(--border-active)' : 'var(--border-color)' }}>
                                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.25rem' }}>
                                  <span style={{ fontSize: '0.85rem', fontWeight: 600 }}>{event.title}</span>
                                  <span style={{ fontFamily: 'var(--font-mono)', fontSize: '0.7rem', color: 'var(--text-secondary)' }}>{event.time}</span>
                                </div>
                                <div style={{ fontSize: '0.7rem', fontFamily: 'var(--font-mono)', color: 'var(--text-secondary)', marginBottom: '0.25rem' }}>
                                  ZONE: {event.zone} | RISK RATING: <span className={event.risk === 'CRITICAL' ? 'text-danger' : 'text-warning'} style={{ fontWeight: 600 }}>{event.risk}</span>
                                </div>
                                <p style={{ fontSize: '0.75rem', color: 'var(--text-primary)', lineHeight: '1.4' }}>
                                  {event.text}
                                </p>
                              </div>
                            </div>
                          ))}
                        </div>
                      </div>
                    )}
                  </>
                )}

              </div>
            </div>
          )}

          {/* TAB PANEL 6: FACILITY THERMAL HEATMAP */}
          {activeTab === 'heatmap' && (
            <div className="heatmap-dashboard-container">
              
              {/* Left filter control sidebar */}
              <div className="hud-widget heatmap-filter-panel">
                <div style={{ flex: 1 }}>
                  <div className="hud-widget-title" style={{ marginBottom: '0.75rem' }}>Filter Parameters</div>
                  
                  <div style={{ marginBottom: '1rem' }}>
                    <label style={{ fontSize: '0.65rem', fontFamily: 'var(--font-mono)', color: 'var(--text-secondary)', display: 'block', marginBottom: '0.3rem' }}>FACILITY</label>
                    <select className="sensors-table-search" style={{ width: '100%' }}>
                      <option>CO-LOC_04 (Steel Core)</option>
                      <option>CO-LOC_05 (Oil & Gas Ref)</option>
                    </select>
                  </div>

                  <div style={{ marginBottom: '1rem' }}>
                    <label style={{ fontSize: '0.65rem', fontFamily: 'var(--font-mono)', color: 'var(--text-secondary)', display: 'block', marginBottom: '0.3rem' }}>BUILDING</label>
                    <select className="sensors-table-search" style={{ width: '100%' }}>
                      <option>Building A - Core Catalyst</option>
                      <option>Building B - Compressor Unit</option>
                    </select>
                  </div>

                  <div style={{ marginBottom: '1rem' }}>
                    <label style={{ fontSize: '0.65rem', fontFamily: 'var(--font-mono)', color: 'var(--text-secondary)', display: 'block', marginBottom: '0.3rem' }}>ACTIVE ZONES</label>
                    <div style={{ display: 'flex', flexDirection: 'column', gap: '0.3rem', fontSize: '0.75rem', fontFamily: 'var(--font-mono)' }}>
                      <label style={{ display: 'flex', gap: '0.5rem', alignItems: 'center' }}><input type="checkbox" defaultChecked /> Sector A: Catalyst</label>
                      <label style={{ display: 'flex', gap: '0.5rem', alignItems: 'center' }}><input type="checkbox" defaultChecked /> Sector B: Compressor</label>
                      <label style={{ display: 'flex', gap: '0.5rem', alignItems: 'center' }}><input type="checkbox" defaultChecked /> Sector C: Reactor Core</label>
                      <label style={{ display: 'flex', gap: '0.5rem', alignItems: 'center' }}><input type="checkbox" defaultChecked /> Sector D: Electrical</label>
                    </div>
                  </div>

                  <div style={{ marginBottom: '1rem' }}>
                    <label style={{ fontSize: '0.65rem', fontFamily: 'var(--font-mono)', color: 'var(--text-secondary)', display: 'block', marginBottom: '0.3rem' }}>EQUIPMENT TYPE</label>
                    <div style={{ display: 'flex', flexDirection: 'column', gap: '0.3rem', fontSize: '0.75rem', fontFamily: 'var(--font-mono)' }}>
                      <label style={{ display: 'flex', gap: '0.5rem', alignItems: 'center' }}><input type="checkbox" defaultChecked /> Reactor Vessels</label>
                      <label style={{ display: 'flex', gap: '0.5rem', alignItems: 'center' }}><input type="checkbox" defaultChecked /> Pumps & Motors</label>
                      <label style={{ display: 'flex', gap: '0.5rem', alignItems: 'center' }}><input type="checkbox" defaultChecked /> SCADA Transmitters</label>
                    </div>
                  </div>

                  <div>
                    <label style={{ fontSize: '0.65rem', fontFamily: 'var(--font-mono)', color: 'var(--text-secondary)', display: 'block', marginBottom: '0.3rem' }}>TEMP THRESHOLD (0 - 200°C)</label>
                    <input type="range" min="0" max="200" defaultValue="100" style={{ width: '100%', accentColor: 'var(--accent-ai)' }} />
                  </div>
                </div>
              </div>

              {/* Center Map/SVG area */}
              <div className="heatmap-center-workspace">
                
                {/* Top Controls bar */}
                <div className="hud-widget" style={{ padding: '0.5rem 1rem', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                  <div style={{ display: 'flex', gap: '0.35rem' }}>
                    {[
                      { id: 'temp', label: 'Temp' },
                      { id: 'gas', label: 'Gas' },
                      { id: 'press', label: 'Press' },
                      { id: 'stress', label: 'Stress' },
                      { id: 'occup', label: 'Occupancy' }
                    ].map(m => (
                      <button 
                        key={m.id} 
                        className="btn-industrial"
                        style={{ padding: '0.25rem 0.5rem', fontSize: '0.65rem', borderColor: heatmapMetric === m.id ? 'var(--border-active)' : 'var(--border-color)', background: heatmapMetric === m.id ? 'rgba(0,124,255,0.08)' : 'var(--surface-color)' }}
                        onClick={() => setHeatmapMetric(m.id)}
                      >
                        {m.label}
                      </button>
                    ))}
                  </div>

                  <div style={{ display: 'flex', gap: '0.5rem' }}>
                    <button className="btn-industrial" style={{ padding: '0.3rem 0.6rem', fontSize: '0.65rem', borderColor: heatmapRefresh ? 'var(--border-active)' : 'var(--border-color)', background: heatmapRefresh ? 'rgba(0,124,255,0.08)' : 'var(--surface-color)' }} onClick={() => setHeatmapRefresh(!heatmapRefresh)}>
                      Auto Refresh: {heatmapRefresh ? 'ON' : 'OFF'}
                    </button>
                    <button className="btn-industrial" style={{ padding: '0.3rem 0.6rem', fontSize: '0.65rem' }} onClick={() => alert('Snapshot captured: CO-LOC_04_thermal.png')}>Snapshot</button>
                    <button className="btn-industrial" style={{ padding: '0.3rem 0.6rem', fontSize: '0.65rem' }} onClick={() => alert('Exporting telemetry spreadsheet logs...')}>Export</button>
                  </div>
                  
                  <button className="btn-industrial" style={{ padding: '0.3rem 0.6rem', fontSize: '0.65rem' }} onClick={() => alert('Historical comparison window loading...')}>Historical Compare</button>
                </div>

                {/* SVG Visualizer */}
                <div className="heatmap-svg-container">
                  <svg width="100%" height="100%" viewBox="0 0 400 240">
                    <defs>
                      <radialGradient id="heat-A" cx="50%" cy="50%" r="50%">
                        <stop offset="0%" stopColor="#10B981" stopOpacity="0.7"/>
                        <stop offset="60%" stopColor="#10B981" stopOpacity="0.2"/>
                        <stop offset="100%" stopColor="#10B981" stopOpacity="0"/>
                      </radialGradient>
                      <radialGradient id="heat-B" cx="50%" cy="50%" r="50%">
                        <stop offset="0%" stopColor="#F59E0B" stopOpacity="0.75"/>
                        <stop offset="60%" stopColor="#F59E0B" stopOpacity="0.25"/>
                        <stop offset="100%" stopColor="#F59E0B" stopOpacity="0"/>
                      </radialGradient>
                      <radialGradient id="heat-C" cx="50%" cy="50%" r="50%">
                        <stop offset="0%" stopColor="#EF4444" stopOpacity="0.8"/>
                        <stop offset="70%" stopColor="#EF4444" stopOpacity="0.3"/>
                        <stop offset="100%" stopColor="#EF4444" stopOpacity="0"/>
                      </radialGradient>
                      <radialGradient id="heat-D" cx="50%" cy="50%" r="50%">
                        <stop offset="0%" stopColor="#007CFF" stopOpacity="0.6"/>
                        <stop offset="60%" stopColor="#007CFF" stopOpacity="0.15"/>
                        <stop offset="100%" stopColor="#007CFF" stopOpacity="0"/>
                      </radialGradient>
                    </defs>

                    <rect x="15" y="15" width="370" height="210" fill="none" stroke="#242930" strokeWidth="1" strokeDasharray="3 3" />
                    
                    <line x1="200" y1="15" x2="200" y2="225" stroke="#242930" strokeWidth="1.5" />
                    <line x1="15" y1="120" x2="385" y2="120" stroke="#242930" strokeWidth="1.5" />

                    <text x="30" y="35" fill="var(--text-secondary)" fontSize="8" fontFamily="var(--font-mono)">SECTOR A: CATALYST</text>
                    <text x="215" y="35" fill="var(--text-secondary)" fontSize="8" fontFamily="var(--font-mono)">SECTOR B: COMPRESSORS</text>
                    <text x="30" y="140" fill="var(--text-secondary)" fontSize="8" fontFamily="var(--font-mono)">SECTOR C: REACTOR CORE</text>
                    <text x="215" y="140" fill="var(--text-secondary)" fontSize="8" fontFamily="var(--font-mono)">SECTOR D: ELECTRICAL</text>

                    <circle cx="100" cy="70" r="50" fill={heatmapMetric === 'gas' ? 'url(#heat-B)' : 'url(#heat-A)'} className="heatmap-pulse" />
                    <circle cx="300" cy="70" r="55" fill={heatmapMetric === 'occup' ? 'url(#heat-A)' : (heatmapMetric === 'stress' ? 'url(#heat-B)' : 'url(#heat-B)')} className="heatmap-pulse" style={{ animationDelay: '0.8s' }} />
                    <circle cx="100" cy="170" r="60" fill={heatmapMetric === 'gas' || heatmapMetric === 'occup' ? 'url(#heat-D)' : 'url(#heat-C)'} className="heatmap-pulse" style={{ animationDelay: '1.6s' }} />
                    <circle cx="300" cy="170" r="45" fill={heatmapMetric === 'occup' ? 'url(#heat-C)' : 'url(#heat-D)'} className="heatmap-pulse" style={{ animationDelay: '2.4s' }} />
                  </svg>
                  
                  <div style={{ position: 'absolute', top: 0, left: 0, width: '100%', height: '100%', pointerEvents: 'none', background: 'linear-gradient(to bottom, transparent, rgba(0, 124, 255, 0.03) 50%, transparent)', animation: 'radar-sweep 6s linear infinite' }} />
                </div>

                {/* Bottom Hotspots list */}
                <div className="heatmap-bottom-table-container">
                  <table className="sensors-table">
                    <thead>
                      <tr>
                        <th>Location Coordinates</th>
                        <th>Measured Metric Value</th>
                        <th>AI Confidence</th>
                        <th>Suggested Preventative Response</th>
                      </tr>
                    </thead>
                    <tbody>
                      {heatmapData.hotspots.map((h, idx) => (
                        <tr key={idx}>
                          <td style={{ color: 'var(--text-primary)', fontWeight: 600 }}>{h.loc}</td>
                          <td className="text-warning">{h.val}</td>
                          <td>{h.conf}</td>
                          <td>{h.response}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>

              </div>

              {/* Right Side Stats sidebar */}
              <div className="hud-widget twin-right-inspector">
                <div className="hud-widget-title" style={{ paddingBottom: '0.4rem', marginBottom: '0.6rem' }}>
                  <span>Live Statistics</span>
                </div>

                <div style={{ display: 'flex', flexDirection: 'column', gap: '0.8rem', fontSize: '0.75rem' }}>
                  <div className="hud-widget" style={{ padding: '0.6rem', background: 'rgba(0,0,0,0.1)' }}>
                    <div style={{ fontSize: '0.65rem', color: 'var(--text-secondary)' }}>MAX CORE TEMP</div>
                    <div className="text-danger" style={{ fontSize: '1.25rem', fontFamily: 'var(--font-mono)', fontWeight: 700 }}>142.4°C</div>
                    <div style={{ fontSize: '0.6rem', color: 'var(--text-secondary)' }}>Registered in Sector C</div>
                  </div>

                  <div className="hud-widget" style={{ padding: '0.6rem', background: 'rgba(0,0,0,0.1)' }}>
                    <div style={{ fontSize: '0.65rem', color: 'var(--text-secondary)' }}>MIN TEMP</div>
                    <div className="text-success" style={{ fontSize: '1.25rem', fontFamily: 'var(--font-mono)', fontWeight: 700 }}>38.6°C</div>
                    <div style={{ fontSize: '0.6rem', color: 'var(--text-secondary)' }}>Registered in Sector D</div>
                  </div>

                  <div className="hud-widget" style={{ padding: '0.6rem', background: 'rgba(0,0,0,0.1)' }}>
                    <div style={{ fontSize: '0.65rem', color: 'var(--text-secondary)' }}>AVERAGE VALUE</div>
                    <div className="text-ai" style={{ fontSize: '1.25rem', fontFamily: 'var(--font-mono)', fontWeight: 700 }}>{heatmapData.avg}</div>
                    <div style={{ fontSize: '0.6rem', color: 'var(--text-secondary)' }}>Across all reporting sensors</div>
                  </div>

                  <div className="telemetry-row"><span className="telemetry-label">Active Hotspots</span><span className="telemetry-value text-warning" style={{ fontWeight: 600 }}>2 Zones</span></div>
                  <div className="telemetry-row"><span className="telemetry-label">Sensors Synced</span><span className="telemetry-value">14,957 / 14,957</span></div>

                  <div style={{ borderTop: '1px solid var(--border-color)', paddingTop: '0.75rem', marginTop: 'auto' }}>
                    <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.6rem', fontFamily: 'var(--font-mono)', color: 'var(--text-secondary)', marginBottom: '0.25rem' }}>
                      <span>Cold</span>
                      <span>Normal</span>
                      <span>Warning</span>
                      <span>Critical</span>
                    </div>
                    <div style={{ height: '8px', borderRadius: '4px', background: 'linear-gradient(to right, #007CFF, #10B981, #F59E0B, #EF4444)', width: '100%' }} />
                    <div style={{ fontSize: '0.65rem', fontFamily: 'var(--font-mono)', color: 'var(--text-secondary)', marginTop: '0.5rem', textxAlign: 'center' }}>
                      SCALE RANGE: {heatmapData.scale}
                    </div>
                  </div>
                </div>
              </div>

            </div>
          )}

          {/* TAB PANEL 7: INCIDENT INVESTIGATION WORKSPACE */}
          {activeTab === 'investigate' && (
            <div className="investigation-workspace">
              
              {/* LEFT PANEL: Incident parameters summary */}
              <div className="hud-widget investigation-left-panel">
                <div className="hud-widget-title">Incident Summary</div>
                <div style={{ display: 'flex', flexDirection: 'column', gap: '0.65rem', fontSize: '0.75rem' }}>
                  <div className="telemetry-row"><span className="telemetry-label">Target ID</span><span className="telemetry-value text-primary" style={{ fontFamily: 'var(--font-mono)' }}>{selectedContext?.id || 'RSK-104'}</span></div>
                  <div className="telemetry-row"><span className="telemetry-label">Risk Severity</span><span className="telemetry-value text-danger" style={{ fontWeight: 600 }}>{selectedContext?.data?.risk_level || 'CRITICAL'}</span></div>
                  <div className="telemetry-row"><span className="telemetry-label">Resolution Status</span><span className="telemetry-value text-warning">IN INVESTIGATION</span></div>
                  <div className="telemetry-row"><span className="telemetry-label">Assigned Zone</span><span className="telemetry-value">{selectedContext?.data?.zone_id || 'Zone C - Tank-04'}</span></div>
                  <div className="telemetry-row"><span className="telemetry-label">Time Detected</span><span className="telemetry-value">08:13:02 UTC</span></div>
                  <div className="telemetry-row"><span className="telemetry-label">AI Confidence</span><span className="telemetry-value text-ai" style={{ fontWeight: 600 }}>{interpolatedTelemetry.risk}</span></div>

                  <div style={{ borderTop: '1px dashed var(--border-color)', paddingTop: '0.5rem', marginTop: '0.25rem' }}>
                    <div style={{ fontSize: '0.6rem', color: 'var(--text-secondary)' }}>AFFECTED PHYSICAL ASSETS:</div>
                    <div style={{ display: 'flex', flexDirection: 'column', gap: '0.25rem', marginTop: '0.2rem' }}>
                      <div className="telemetry-row"><span className="telemetry-label">Reactor Core</span><span className="telemetry-value text-danger">TANK-04</span></div>
                      <div className="telemetry-row"><span className="telemetry-label">Main Bypass</span><span className="telemetry-value text-warning">VALVE-12</span></div>
                      <div className="telemetry-row"><span className="telemetry-label">Telemetry Gasket</span><span className="telemetry-value">SNSR-T104</span></div>
                    </div>
                  </div>

                  <div style={{ borderTop: '1px dashed var(--border-color)', paddingTop: '0.5rem', marginTop: '0.25rem' }}>
                    <div style={{ fontSize: '0.6rem', color: 'var(--text-secondary)' }}>FORENSIC TIMELINE REPLAY STATUS:</div>
                    <div style={{ fontSize: '0.7rem', color: 'var(--text-primary)', marginTop: '0.15rem' }}>
                      Replay index currently locked at <strong className="text-ai">{replayProgress}%</strong>. 
                      Scrub timeline below to analyze transient thermal variations.
                    </div>
                  </div>
                </div>
              </div>

              {/* CENTER PANEL: Reasoning chain and Node link graph */}
              <div className="investigation-center-panel">
                
                {/* Root Cause reasoning flowchart */}
                <div className="hud-widget">
                  <div className="hud-widget-title">Visualized Reasoning Chain</div>
                  <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem', padding: '0.5rem 0' }}>
                    {[
                      { label: 'Thermal Sensor Spike (SNSR-T104)', time: '08:13:02', conf: '99%', src: 'SCADA Telemetry' },
                      { label: 'Reactor Pressure build-up (SNSR-P104)', time: '08:15:10', conf: '99%', src: 'SCADA Telemetry' },
                      { label: 'Personnel Hot Work active (PTW-804)', time: '07:30:00', conf: '100%', src: 'Permit Database' },
                      { label: 'Safety Operator present (W-124)', time: '08:05:00', conf: '98%', src: 'Smartband Wearable' }
                    ].map((node, i) => (
                      <React.Fragment key={i}>
                        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', background: 'rgba(255,255,255,0.02)', border: '1px solid var(--border-color)', padding: '0.4rem 0.75rem', borderRadius: '2px', fontSize: '0.7rem' }}>
                          <div>
                            <span style={{ fontWeight: 600, color: 'var(--text-primary)' }}>{node.label}</span>
                            <span style={{ color: 'var(--text-disabled)', marginLeft: '1rem' }}>{node.src}</span>
                          </div>
                          <div>
                            <span style={{ marginRight: '1rem' }}>{node.time} UTC</span>
                            <span>Confidence: <strong className="text-ai">{node.conf}</strong></span>
                          </div>
                        </div>
                        {i < 3 && <div style={{ textAlign: 'center', color: 'var(--text-disabled)', fontSize: '0.7rem', margin: '-0.25rem 0' }}>▼</div>}
                      </React.Fragment>
                    ))}
                  </div>
                </div>

                {/* Event Correlation Graph SVG */}
                <div className="hud-widget">
                  <div className="hud-widget-title">Entity Event Correlation Graph</div>
                  <svg className="node-link-svg" height="220" viewBox="0 0 500 220">
                    <line x1="80" y1="110" x2="160" y2="60" stroke="#EF4444" strokeWidth="2" strokeDasharray="3 3" />
                    <line x1="80" y1="110" x2="160" y2="160" stroke="#F59E0B" strokeWidth="1.5" />
                    <line x1="160" y1="60" x2="280" y2="110" stroke="#EF4444" strokeWidth="2" />
                    <line x1="160" y1="160" x2="280" y2="110" stroke="#F59E0B" strokeWidth="1.5" />
                    <line x1="280" y1="110" x2="420" y2="110" stroke="#EF4444" strokeWidth="2.5" />

                    <g transform="translate(30, 90)">
                      <rect width="90" height="40" rx="3" fill="#121418" stroke="#EF4444" strokeWidth="1" />
                      <text x="45" y="18" fill="var(--text-primary)" fontSize="8" textAnchor="middle" fontFamily="var(--font-mono)">SNSR-T104</text>
                      <text x="45" y="30" fill="var(--accent-danger)" fontSize="7" textAnchor="middle" fontFamily="var(--font-mono)">{interpolatedTelemetry.temp}</text>
                    </g>

                    <g transform="translate(130, 40)">
                      <rect width="80" height="35" rx="3" fill="#121418" stroke="#F59E0B" strokeWidth="1" />
                      <text x="40" y="16" fill="var(--text-primary)" fontSize="7" textAnchor="middle" fontFamily="var(--font-mono)">PTW-804</text>
                      <text x="40" y="27" fill="var(--accent-warning)" fontSize="7" textAnchor="middle" fontFamily="var(--font-mono)">HOT WORK</text>
                    </g>

                    <g transform="translate(130, 140)">
                      <rect width="80" height="35" rx="3" fill="#121418" stroke="#10B981" strokeWidth="1" />
                      <text x="40" y="16" fill="var(--text-primary)" fontSize="7" textAnchor="middle" fontFamily="var(--font-mono)">W-124 (Madhu)</text>
                      <text x="40" y="27" fill="var(--accent-success)" fontSize="7" textAnchor="middle" fontFamily="var(--font-mono)">IN ZONE C</text>
                    </g>

                    <g transform="translate(250, 90)">
                      <rect width="80" height="40" rx="3" fill="#121418" stroke="#007CFF" strokeWidth="1" />
                      <text x="40" y="18" fill="var(--text-primary)" fontSize="8" textAnchor="middle" fontFamily="var(--font-mono)">TANK-04</text>
                      <text x="40" y="30" fill="var(--accent-danger)" fontSize="7" textAnchor="middle" fontFamily="var(--font-mono)">{interpolatedTelemetry.status}</text>
                    </g>

                    <g transform="translate(380, 90)">
                      <rect width="100" height="40" rx="3" fill="#121418" stroke="#EF4444" strokeWidth="1.5" />
                      <text x="50" y="18" fill="var(--text-primary)" fontSize="8" textAnchor="middle" fontFamily="var(--font-mono)">RSK-104 (AI)</text>
                      <text x="50" y="30" fill="var(--accent-danger)" fontSize="7" textAnchor="middle" fontFamily="var(--font-mono)">CRITICAL ({interpolatedTelemetry.risk})</text>
                    </g>
                  </svg>
                </div>

              </div>

              {/* RIGHT PANEL: Regulations, evidence and recommended mitigations */}
              <div className="hud-widget investigation-right-panel">
                
                {/* Standards Compliance panel */}
                <div style={{ borderBottom: '1px solid var(--border-color)', paddingBottom: '0.75rem' }}>
                  <div className="hud-widget-title" style={{ padding: 0, border: 'none', marginBottom: '0.4rem' }}>Compliance & Regulations</div>
                  <div style={{ display: 'flex', flexDirection: 'column', gap: '0.4rem', fontSize: '0.7rem' }}>
                    {[
                      { standard: 'OISD-STD-105 Clause 4.2.1', status: 'FAIL', reason: 'Hot work permitted in active thermal alert envelope.' },
                      { standard: 'OSHA 1910.119 PSM boundaries', status: 'FAIL', reason: 'Vessel core pressure limits exceeded safety bounds.' },
                      { standard: 'Internal Safety SOP Section 4', status: 'PASS', reason: 'Emergency automatic auxiliary bypass Valve-12 active.' }
                    ].map((c, i) => (
                      <div key={i} style={{ background: 'rgba(255,255,255,0.02)', border: '1px solid var(--border-color)', padding: '0.4rem', borderRadius: '2px' }}>
                        <div style={{ display: 'flex', justifyContent: 'space-between', fontWeight: 600 }}>
                          <span>{c.standard}</span>
                          <span className={c.status === 'PASS' ? 'text-success' : 'text-danger'}>{c.status}</span>
                        </div>
                        <div style={{ fontSize: '0.65rem', color: 'var(--text-secondary)', marginTop: '0.15rem' }}>{c.reason}</div>
                      </div>
                    ))}
                  </div>
                </div>

                {/* Similar historical incidents comparing */}
                <div style={{ borderBottom: '1px solid var(--border-color)', paddingBottom: '0.75rem', marginTop: '0.25rem' }}>
                  <div className="hud-widget-title" style={{ padding: 0, border: 'none', marginBottom: '0.4rem' }}>Historical Incidents comparisons</div>
                  <div style={{ display: 'flex', flexDirection: 'column', gap: '0.4rem', fontSize: '0.7rem' }}>
                    {HISTORICAL_INCIDENTS.map((inc) => (
                      <button 
                        key={inc.name} 
                        className={`sidebar-nav-btn ${selectedHistIncident?.name === inc.name ? 'active' : ''}`}
                        style={{ padding: '0.4rem 0.5rem', display: 'flex', flexDirection: 'column', alignItems: 'flex-start', gap: '0.15rem' }}
                        onClick={() => setSelectedHistIncident(inc)}
                      >
                        <div style={{ display: 'flex', justifyContent: 'space-between', width: '100%', fontWeight: 600 }}>
                          <span>{inc.name}</span>
                          <span className="text-ai">{inc.score} Match</span>
                        </div>
                        <div style={{ fontSize: '0.6rem', color: 'var(--text-secondary)' }}>Outcome: {inc.outcome}</div>
                      </button>
                    ))}
                  </div>
                  {selectedHistIncident && (
                    <div style={{ background: 'rgba(0,124,255,0.04)', border: '1px dashed rgba(0,124,255,0.3)', padding: '0.5rem', fontSize: '0.65rem', color: 'var(--text-secondary)', marginTop: '0.4rem', borderRadius: '2px' }}>
                      <strong>Forensic Lessons Learned:</strong> {selectedHistIncident.lessons}
                    </div>
                  )}
                </div>

                {/* Recommended mitigation actions list */}
                <div>
                  <div className="hud-widget-title" style={{ padding: 0, border: 'none', marginBottom: '0.4rem' }}>Recommended mitigations</div>
                  <div style={{ display: 'flex', flexDirection: 'column', gap: '0.4rem', fontSize: '0.7rem' }}>
                    {[
                      { action: 'Route coolant bypass Valve-12', priority: 'HIGH', reduction: '92%', team: 'Operator Console' },
                      { action: 'Emergency depressurize catalyst core', priority: 'HIGH', reduction: '88%', team: 'Control Room' },
                      { action: 'Evacuate Sector C gantry platforms', priority: 'MEDIUM', reduction: '45%', team: 'Field Crew' }
                    ].map((rec, i) => (
                      <div key={i} style={{ background: 'rgba(16, 185, 129, 0.02)', border: '1px solid rgba(16, 185, 129, 0.2)', padding: '0.4rem', borderRadius: '2px' }}>
                        <div style={{ display: 'flex', justifyContent: 'space-between', fontWeight: 600 }}>
                          <span className="text-success">{rec.action}</span>
                          <span className="badge-status" style={{ fontSize: '0.55rem', padding: '0.05rem 0.25rem' }}>{rec.priority}</span>
                        </div>
                        <div style={{ fontSize: '0.65rem', color: 'var(--text-secondary)', marginTop: '0.15rem' }}>
                          Risk Reduction: <strong className="text-primary">{rec.reduction}</strong> | Team: {rec.team}
                        </div>
                      </div>
                    ))}
                  </div>
                </div>

              </div>

              {/* BOTTOM PANEL: Chronological Incident Replay Scrubber */}
              <div className="investigation-bottom-panel">
                <div style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
                  <button 
                    className="btn-industrial" 
                    style={{ padding: '0.4rem 0.75rem', fontSize: '0.7rem', width: '80px', borderColor: isReplayPlaying ? 'var(--accent-warning)' : 'var(--accent-success)' }}
                    onClick={() => setIsReplayPlaying(!isReplayPlaying)}
                  >
                    {isReplayPlaying ? '■ PAUSE' : '▶ PLAY'}
                  </button>
                  
                  <div style={{ flex: 1, display: 'flex', flexDirection: 'column', gap: '0.2rem' }}>
                    <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.65rem', fontFamily: 'var(--font-mono)', color: 'var(--text-secondary)' }}>
                      <span>REPLAY TIME: 08:00:00 (Nominal)</span>
                      <span className="text-ai" style={{ fontWeight: 600 }}>SCENARIO POINT: {replayProgress}% ({isReplayPlaying ? 'PLAYBACK ACTIVE' : 'SCRUBBING MODE'})</span>
                      <span>INCIDENT: 08:24:00 (Peak Dev)</span>
                    </div>
                    <input 
                      type="range" 
                      min="0" 
                      max="100" 
                      value={replayProgress} 
                      className="replay-scrubber"
                      onChange={(e) => setReplayProgress(parseInt(e.target.value))}
                    />
                  </div>
                </div>
              </div>

            </div>
          )}

          {/* TAB PANEL 8: RESPONSE ORCHESTRATION CENTER (Phase 5) */}
          {activeTab === 'response' && (
            <div style={{ display: 'grid', gridTemplateRows: '1fr auto', gap: '1rem', height: '100%', overflow: 'hidden' }}>
              
              {/* TOP ROW: Incident summary, Playbook flow, Team coordination */}
              <div style={{ display: 'grid', gridTemplateColumns: '1.2fr 1.6fr 1.2fr', gap: '1rem', overflow: 'hidden' }}>
                
                {/* 1. Incident Command Summary */}
                <div className="hud-widget" style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem', background: 'rgba(12,14,18,0.85)' }}>
                  <div className="hud-widget-title">Incident Command Summary</div>
                  
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', background: 'rgba(255,255,255,0.01)', border: '1px solid var(--border-color)', padding: '0.5rem', borderRadius: '2px' }}>
                    <div>
                      <div style={{ fontSize: '0.5rem', color: 'var(--text-disabled)', fontFamily: 'var(--font-mono)' }}>INCIDENT ID</div>
                      <strong style={{ fontSize: '0.8rem', color: 'var(--text-primary)', fontFamily: 'var(--font-mono)' }}>{responseIncident.id}</strong>
                    </div>
                    <span className={`badge-status ${responseIncident.severity === 'CRITICAL' ? 'danger' : 'warning'}`} style={{ fontSize: '0.55rem', padding: '0.1rem 0.35rem' }}>
                      {responseIncident.severity}
                    </span>
                  </div>

                  <div style={{ display: 'flex', flexDirection: 'column', gap: '0.4rem', fontSize: '0.7rem' }}>
                    <div className="telemetry-row"><span className="telemetry-label">Status</span><span className="telemetry-value text-danger" style={{ fontWeight: 'bold' }}>{responseIncident.status}</span></div>
                    <div className="telemetry-row"><span className="telemetry-label">Assigned Zone</span><span className="telemetry-value">{responseIncident.zone}</span></div>
                    <div className="telemetry-row"><span className="telemetry-label">Affected Equipment</span><span className="telemetry-value">{responseIncident.equipment}</span></div>
                    <div className="telemetry-row"><span className="telemetry-label">Detection Time</span><span className="telemetry-value">{responseIncident.detectionTime}</span></div>
                    <div className="telemetry-row"><span className="telemetry-label">Time Since Detection</span><span className="telemetry-value">{responseIncident.timeSince}</span></div>
                    <div className="telemetry-row"><span className="telemetry-label">Current Risk Score</span><span className="telemetry-value text-warning">{responseIncident.riskScore}</span></div>
                    <div className="telemetry-row"><span className="telemetry-label">Escalation Prob</span><span className="telemetry-value text-danger">{responseIncident.escalationProb}</span></div>
                    <div className="telemetry-row"><span className="telemetry-label">Incident Commander</span><span className="telemetry-value">{responseIncident.commander}</span></div>
                    <div className="telemetry-row"><span className="telemetry-label">Active Plan</span><span className="telemetry-value text-ai" style={{ fontWeight: 600 }}>{responseIncident.plan}</span></div>
                  </div>

                  <div style={{ marginTop: 'auto', display: 'flex', gap: '0.5rem' }}>
                    <button className="btn-industrial" style={{ flex: 1, borderColor: 'var(--accent-warning)', color: 'var(--accent-warning)', padding: '0.35rem', fontSize: '0.65rem' }} onClick={() => window.alert('Incident Escalation Mode Engaged')}>Escalate</button>
                    <button className="btn-industrial" style={{ flex: 1, borderColor: 'var(--accent-success)', color: 'var(--accent-success)', padding: '0.35rem', fontSize: '0.65rem' }} onClick={() => window.alert('Incident Marked as Contained')}>Contain</button>
                  </div>
                </div>

                {/* 2. Response Playbook Engine */}
                <div className="hud-widget" style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem', overflowY: 'auto', background: 'rgba(12,14,18,0.85)' }}>
                  <div className="hud-widget-title">Response Playbook Engine</div>
                  
                  <div style={{ display: 'flex', flexDirection: 'column', gap: '0.15rem', padding: '0.5rem 0' }}>
                    {responsePlaybook.map((step, idx) => {
                      let statusColor = 'var(--text-disabled)';
                      let glow = false;
                      if (step.status === 'Completed') statusColor = 'var(--accent-success)';
                      if (step.status === 'Running') {
                        statusColor = 'var(--accent-ai)';
                        glow = true;
                      }
                      if (step.status === 'Failed') statusColor = 'var(--accent-danger)';

                      return (
                        <div key={idx} style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', width: '100%' }}>
                          <div style={{ 
                            width: '100%', 
                            border: '1px solid var(--border-color)', 
                            padding: '0.4rem 0.65rem', 
                            borderRadius: '2px', 
                            background: glow ? 'rgba(0,124,255,0.04)' : 'rgba(255,255,255,0.01)',
                            borderColor: glow ? 'var(--accent-ai)' : 'var(--border-color)',
                            display: 'flex', 
                            justifyContent: 'space-between', 
                            alignItems: 'center',
                            animation: glow ? 'pulse 2s infinite' : 'none'
                          }}>
                            <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                              <span style={{ fontSize: '0.65rem', fontWeight: 'bold', color: statusColor, width: '15px' }}>{idx + 1}</span>
                              <span style={{ fontSize: '0.7rem', color: 'var(--text-primary)', fontWeight: glow ? 'bold' : 'normal' }}>{step.label}</span>
                            </div>
                            <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                              <span style={{ fontSize: '0.55rem', color: 'var(--text-disabled)', fontFamily: 'var(--font-mono)' }}>{step.time || 'Pending'}</span>
                              <span style={{ fontSize: '0.55rem', fontWeight: 'bold', color: statusColor, textTransform: 'uppercase' }}>{step.status}</span>
                            </div>
                          </div>
                          {idx < responsePlaybook.length - 1 && (
                            <div style={{ height: '10px', width: '1px', borderLeft: '1px dashed var(--border-color)', margin: '0.1rem 0' }} />
                          )}
                        </div>
                      );
                    })}
                  </div>
                </div>

                {/* 3. Resource Coordination Center */}
                <div className="hud-widget" style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem', overflowY: 'auto', background: 'rgba(12,14,18,0.85)' }}>
                  <div className="hud-widget-title">Resource Coordination</div>
                  
                  <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
                    {responseTeams.map((team, idx) => {
                      let statusColor = 'var(--text-disabled)';
                      if (team.status === 'Responding' || team.status === 'En Route') statusColor = 'var(--accent-warning)';
                      if (team.status === 'Completed') statusColor = 'var(--accent-success)';
                      if (team.status === 'Assigned') statusColor = 'var(--accent-ai)';

                      return (
                        <div key={idx} style={{ border: '1px solid var(--border-color)', background: 'rgba(255,255,255,0.01)', padding: '0.45rem', borderRadius: '2px', fontSize: '0.65rem' }}>
                          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', borderBottom: '1px dashed var(--border-color)', paddingBottom: '0.2rem', marginBottom: '0.3rem' }}>
                            <strong style={{ color: 'var(--text-primary)' }}>{team.team}</strong>
                            <span style={{ color: statusColor, fontWeight: 'bold', textTransform: 'uppercase', fontSize: '0.55rem' }}>{team.status}</span>
                          </div>
                          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '0.25rem', color: 'var(--text-secondary)' }}>
                            <div>Leader: <span style={{ color: 'var(--text-primary)' }}>{team.leader}</span></div>
                            <div>Zone: <span style={{ color: 'var(--text-primary)' }}>{team.zone}</span></div>
                            <div>ETA: <span style={{ color: 'var(--text-primary)' }}>{team.eta}</span></div>
                            <div>Comm: <span style={{ color: 'var(--text-primary)' }}>{team.comm}</span></div>
                          </div>
                          <div style={{ marginTop: '0.25rem', color: 'var(--text-disabled)', fontSize: '0.6rem' }}>
                            Task: {team.task}
                          </div>
                        </div>
                      );
                    })}
                  </div>
                </div>

              </div>

              {/* 4. Live Execution Timeline */}
              <div className="hud-widget" style={{ display: 'flex', flexDirection: 'column', gap: '0.4rem', height: '140px', background: 'rgba(12,14,18,0.85)' }}>
                <div className="hud-widget-title" style={{ paddingBottom: '0.25rem', borderBottom: '1px solid var(--border-color)' }}>Live Response Chronology Log</div>
                <div style={{ flex: 1, overflowY: 'auto', display: 'flex', flexDirection: 'column', gap: '0.35rem' }}>
                  {responseTimeline.map((item, idx) => (
                    <div key={idx} style={{ display: 'flex', gap: '1rem', fontSize: '0.65rem', borderBottom: '1px dashed rgba(255,255,255,0.02)', paddingBottom: '0.2rem' }}>
                      <span style={{ color: 'var(--text-disabled)', fontFamily: 'var(--font-mono)', minWidth: '70px' }}>{item.time}</span>
                      <span className="text-ai" style={{ fontWeight: 'bold', minWidth: '80px' }}>{item.type}</span>
                      <span style={{ color: 'var(--text-primary)' }}>{item.message}</span>
                    </div>
                  ))}
                </div>
              </div>

            </div>
          )}

          {/* TAB PANEL 9: RECOVERY MANAGEMENT CENTER (Phase 5) */}
          {activeTab === 'recovery' && (
            <div style={{ display: 'grid', gridTemplateRows: '1fr auto', gap: '1rem', height: '100%', overflow: 'hidden' }}>
              
              {/* TOP ROW: Split 3-ways */}
              <div style={{ display: 'grid', gridTemplateColumns: '1.2fr 1.6fr 1.2fr', gap: '1rem', overflow: 'hidden' }}>
                
                {/* 1. Recovery Status Overview & Lessons Learned */}
                <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem', overflowY: 'auto' }}>
                  
                  {/* Status Overview */}
                  <div className="hud-widget" style={{ display: 'flex', flexDirection: 'column', gap: '0.65rem', background: 'rgba(12,14,18,0.85)' }}>
                    <div className="hud-widget-title">Recovery Status Overview</div>
                    
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', background: 'rgba(255,255,255,0.01)', border: '1px solid var(--border-color)', padding: '0.45rem', borderRadius: '2px' }}>
                      <div>
                        <div style={{ fontSize: '0.5rem', color: 'var(--text-disabled)', fontFamily: 'var(--font-mono)' }}>RECOVERY ID</div>
                        <strong style={{ fontSize: '0.75rem', color: 'var(--text-primary)', fontFamily: 'var(--font-mono)' }}>{recoveryIncident.id}</strong>
                      </div>
                      <span className="badge-status" style={{ fontSize: '0.55rem', padding: '0.1rem 0.35rem', borderColor: 'var(--accent-ai)', color: 'var(--accent-ai)' }}>
                        PHASE: {recoveryIncident.phase}
                      </span>
                    </div>

                    {/* Progress Bar */}
                    <div style={{ display: 'flex', flexDirection: 'column', gap: '0.2rem' }}>
                      <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.6rem', fontFamily: 'var(--font-mono)' }}>
                        <span>RECOVERY PROGRESS</span>
                        <span className="text-ai">{recoveryIncident.progress}%</span>
                      </div>
                      <div style={{ height: '6px', background: 'rgba(255,255,255,0.05)', borderRadius: '3px', overflow: 'hidden' }}>
                        <div style={{ width: `${recoveryIncident.progress}%`, height: '100%', backgroundColor: 'var(--accent-ai)', transition: 'width 0.5s ease-in-out' }} />
                      </div>
                    </div>

                    {/* Readiness Score Progress Bar */}
                    <div style={{ display: 'flex', flexDirection: 'column', gap: '0.2rem' }}>
                      <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.6rem', fontFamily: 'var(--font-mono)' }}>
                        <span>PLANT READINESS SCORE</span>
                        <span className="text-success">{recoveryIncident.readiness}%</span>
                      </div>
                      <div style={{ height: '6px', background: 'rgba(255,255,255,0.05)', borderRadius: '3px', overflow: 'hidden' }}>
                        <div style={{ width: `${recoveryIncident.readiness}%`, height: '100%', backgroundColor: 'var(--accent-success)', transition: 'width 0.5s ease-in-out' }} />
                      </div>
                    </div>

                    <div style={{ display: 'flex', flexDirection: 'column', gap: '0.35rem', fontSize: '0.65rem' }}>
                      <div className="telemetry-row"><span className="telemetry-label">Incident Ref</span><span className="telemetry-value text-primary" style={{ fontFamily: 'var(--font-mono)' }}>{recoveryIncident.incidentRef}</span></div>
                      <div className="telemetry-row"><span className="telemetry-label">Downtime elapsed</span><span className="telemetry-value text-danger">{recoveryIncident.downtime}</span></div>
                      <div className="telemetry-row"><span className="telemetry-label">Est. Remaining Time</span><span className="telemetry-value text-warning">{recoveryIncident.estRemaining}</span></div>
                      <div className="telemetry-row"><span className="telemetry-label">Recovery Lead</span><span className="telemetry-value">{recoveryIncident.lead}</span></div>
                      <div className="telemetry-row"><span className="telemetry-label">Recovery Priority</span><span className="telemetry-value text-warning" style={{ fontWeight: 'bold' }}>{recoveryIncident.priority}</span></div>
                    </div>
                  </div>

                  {/* 5. Lessons Learned */}
                  <div className="hud-widget" style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem', background: 'rgba(12,14,18,0.85)' }}>
                    <div className="hud-widget-title">Lessons Learned & Post-Mortem</div>
                    <div style={{ display: 'flex', flexDirection: 'column', gap: '0.45rem', fontSize: '0.65rem' }}>
                      <div>
                        <div style={{ fontSize: '0.55rem', color: 'var(--text-disabled)', fontWeight: 600 }}>PRIMARY CAUSE:</div>
                        <div style={{ color: 'var(--text-primary)', marginTop: '0.15rem' }}>{recoveryLessons.cause}</div>
                      </div>
                      <div>
                        <div style={{ fontSize: '0.55rem', color: 'var(--text-disabled)', fontWeight: 600 }}>CONTRIBUTING FACTORS:</div>
                        <div style={{ color: 'var(--text-primary)', marginTop: '0.15rem' }}>{recoveryLessons.factors}</div>
                      </div>
                      <div>
                        <div style={{ fontSize: '0.55rem', color: 'var(--text-disabled)', fontWeight: 600 }}>SUCCESSFUL MITIGATIONS:</div>
                        <div style={{ color: 'var(--text-primary)', marginTop: '0.15rem' }}>{recoveryLessons.actions}</div>
                      </div>
                      <div style={{ borderTop: '1px dashed var(--border-color)', paddingTop: '0.4rem', display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '0.4rem' }}>
                        <div>
                          <div style={{ fontSize: '0.55rem', color: 'var(--text-disabled)', fontWeight: 600 }}>SOP UPDATE:</div>
                          <span style={{ color: 'var(--accent-ai)', fontWeight: 600 }}>{recoveryLessons.sopUpdates}</span>
                        </div>
                        <div>
                          <div style={{ fontSize: '0.55rem', color: 'var(--text-disabled)', fontWeight: 600 }}>EST RISK REDUCTION:</div>
                          <span style={{ color: 'var(--accent-success)', fontWeight: 600 }}>{recoveryLessons.riskReduction}</span>
                        </div>
                      </div>
                    </div>
                  </div>

                </div>

                {/* 2. Recovery Checklist Engine */}
                <div className="hud-widget" style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem', overflowY: 'auto', background: 'rgba(12,14,18,0.85)' }}>
                  <div className="hud-widget-title">Recovery Checklist Engine</div>
                  
                  <div style={{ display: 'flex', flexDirection: 'column', gap: '0.15rem', padding: '0.5rem 0' }}>
                    {recoveryChecklist.map((step, idx) => {
                      let statusColor = 'var(--text-disabled)';
                      let glow = false;
                      if (step.status === 'Completed') statusColor = 'var(--accent-success)';
                      if (step.status === 'Running') {
                        statusColor = 'var(--accent-ai)';
                        glow = true;
                      }
                      if (step.status === 'Blocked') statusColor = 'var(--accent-warning)';
                      if (step.status === 'Failed') statusColor = 'var(--accent-danger)';

                      return (
                        <div key={idx} style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', width: '100%' }}>
                          <div style={{ 
                            width: '100%', 
                            border: '1px solid var(--border-color)', 
                            padding: '0.4rem 0.65rem', 
                            borderRadius: '2px', 
                            background: glow ? 'rgba(0,124,255,0.04)' : 'rgba(255,255,255,0.01)',
                            borderColor: glow ? 'var(--accent-ai)' : 'var(--border-color)',
                            display: 'flex', 
                            justifyContent: 'space-between', 
                            alignItems: 'center',
                            animation: glow ? 'pulse 2s infinite' : 'none'
                          }}>
                            <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                              <span style={{ fontSize: '0.65rem', fontWeight: 'bold', color: statusColor, width: '15px' }}>{idx + 1}</span>
                              <span style={{ fontSize: '0.7rem', color: 'var(--text-primary)', fontWeight: glow ? 'bold' : 'normal' }}>{step.label}</span>
                            </div>
                            <span style={{ fontSize: '0.55rem', fontWeight: 'bold', color: statusColor, textTransform: 'uppercase' }}>{step.status}</span>
                          </div>
                          {idx < recoveryChecklist.length - 1 && (
                            <div style={{ height: '8px', width: '1px', borderLeft: '1px dashed var(--border-color)', margin: '0.1rem 0' }} />
                          )}
                        </div>
                      );
                    })}
                  </div>
                </div>

                {/* 3. Equipment Recovery Inspector */}
                <div className="hud-widget" style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem', overflowY: 'auto', background: 'rgba(12,14,18,0.85)' }}>
                  <div className="hud-widget-title">Equipment Recovery Inspector</div>
                  
                  <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
                    {recoveryEquipment.map((item, idx) => {
                      let statusColor = 'var(--text-disabled)';
                      if (item.opStatus === 'Nominal' || item.opStatus === 'Restored') statusColor = 'var(--accent-success)';
                      if (item.opStatus === 'Offline' || item.opStatus === 'Restricted') statusColor = 'var(--accent-danger)';

                      return (
                        <div key={idx} style={{ border: '1px solid var(--border-color)', background: 'rgba(255,255,255,0.01)', padding: '0.45rem', borderRadius: '2px', fontSize: '0.65rem' }}>
                          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', borderBottom: '1px dashed var(--border-color)', paddingBottom: '0.2rem', marginBottom: '0.3rem' }}>
                            <strong style={{ color: 'var(--text-primary)' }}>{item.asset}</strong>
                            <span style={{ color: statusColor, fontWeight: 'bold', textTransform: 'uppercase', fontSize: '0.55rem' }}>{item.opStatus}</span>
                          </div>
                          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '0.25rem', color: 'var(--text-secondary)' }}>
                            <div>Inspect: <span style={{ color: 'var(--text-primary)' }}>{item.inspectStatus}</span></div>
                            <div>Health: <span style={{ color: 'var(--accent-success)' }}>{item.health}</span></div>
                            <div>Restart: <span style={{ color: 'var(--text-primary)' }}>{item.estRestart}</span></div>
                            <div>Engineer: <span style={{ color: 'var(--text-primary)' }}>{item.engineer}</span></div>
                          </div>
                          <div style={{ marginTop: '0.25rem', color: 'var(--text-disabled)', fontSize: '0.6rem' }}>
                            Maint: {item.maintRequired}
                          </div>
                        </div>
                      );
                    })}
                  </div>
                </div>

              </div>

              {/* 4. Recovery Timeline */}
              <div className="hud-widget" style={{ display: 'flex', flexDirection: 'column', gap: '0.4rem', height: '140px', background: 'rgba(12,14,18,0.85)' }}>
                <div className="hud-widget-title" style={{ paddingBottom: '0.25rem', borderBottom: '1px solid var(--border-color)' }}>Post-Incident Recovery Timeline</div>
                <div style={{ flex: 1, overflowY: 'auto', display: 'flex', flexDirection: 'column', gap: '0.35rem' }}>
                  {recoveryTimeline.map((item, idx) => (
                    <div key={idx} style={{ display: 'flex', gap: '1rem', fontSize: '0.65rem', borderBottom: '1px dashed rgba(255,255,255,0.02)', paddingBottom: '0.2rem' }}>
                      <span style={{ color: 'var(--text-disabled)', fontFamily: 'var(--font-mono)', minWidth: '70px' }}>{item.time}</span>
                      <span className="text-ai" style={{ fontWeight: 'bold', minWidth: '80px' }}>{item.type}</span>
                      <span style={{ color: 'var(--text-primary)' }}>{item.message}</span>
                    </div>
                  ))}
                </div>
              </div>

            </div>
          )}

          {/* TAB PANEL 10: ASSET HEALTH & PREDICTIVE MAINTENANCE CENTER (Phase 5) */}
          {activeTab === 'assets' && (
            <div style={{ display: 'grid', gridTemplateRows: 'auto 1fr auto', gap: '1rem', height: '100%', overflow: 'hidden' }}>
              
              {/* ROW 1: Fleet Health Overview KPIs */}
              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(8, 1fr)', gap: '0.75rem' }}>
                {[
                  { label: 'TOTAL ASSETS', val: assetHealthFleet.total, color: 'var(--text-primary)' },
                  { label: 'HEALTHY ASSETS', val: assetHealthFleet.healthy, color: 'var(--accent-success)' },
                  { label: 'WARNING ASSETS', val: assetHealthFleet.warning, color: 'var(--accent-warning)' },
                  { label: 'CRITICAL ASSETS', val: assetHealthFleet.critical, color: 'var(--accent-danger)' },
                  { label: 'AVG HEALTH SCORE', val: `${assetHealthFleet.avgHealth}%`, color: 'var(--accent-success)' },
                  { label: 'AVG RUL (DAYS)', val: assetHealthFleet.avgRul, color: 'var(--accent-ai)' },
                  { label: 'MAINT DUE TODAY', val: assetHealthFleet.maintDue, color: 'var(--accent-warning)' },
                  { label: 'ACTIVE WORK ORDERS', val: assetHealthFleet.activeOrders, color: 'var(--accent-ai)' }
                ].map((kpi, idx) => (
                  <div key={idx} className="hud-widget" style={{ padding: '0.45rem', display: 'flex', flexDirection: 'column', gap: '0.2rem', minWidth: 0 }}>
                    <span style={{ fontSize: '0.5rem', color: 'var(--text-disabled)', whiteSpace: 'nowrap', textOverflow: 'ellipsis', overflow: 'hidden' }}>{kpi.label}</span>
                    <strong style={{ fontSize: '0.85rem', color: kpi.color, fontFamily: 'var(--font-mono)' }}>{kpi.val}</strong>
                    {/* Tiny KPI sparkline */}
                    <svg width="100%" height="10" style={{ marginTop: '0.15rem' }}>
                      <path d={`M0,5 Q15,${idx % 2 === 0 ? 1 : 9} 30,5 T60,5 T90,${idx % 3 === 0 ? 2 : 8} T120,5`} fill="none" stroke={idx % 2 === 0 ? 'var(--accent-success)' : 'var(--accent-ai)'} strokeWidth="1" />
                    </svg>
                  </div>
                ))}
              </div>

              {/* ROW 2: Split columns */}
              <div style={{ display: 'grid', gridTemplateColumns: '1.3fr 1.5fr 1.2fr', gap: '1rem', overflow: 'hidden' }}>
                
                {/* Panel 2. Asset Health Explorer */}
                <div className="hud-widget" style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem', overflow: 'hidden', background: 'rgba(12,14,18,0.85)' }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                    <div className="hud-widget-title" style={{ margin: 0, padding: 0, border: 'none' }}>Asset Health Explorer</div>
                    
                    {/* Filters */}
                    <div style={{ display: 'flex', gap: '0.25rem' }}>
                      {['ALL', 'CRITICAL', 'WARNING', 'NOMINAL'].map(f => (
                        <button 
                          key={f} 
                          className="btn-industrial" 
                          style={{ padding: '0.15rem 0.35rem', fontSize: '0.55rem', background: assetFilter === f ? 'rgba(0,124,255,0.08)' : 'var(--surface-color)', borderColor: assetFilter === f ? 'var(--border-active)' : 'var(--border-color)' }}
                          onClick={() => setAssetFilter(f)}
                        >
                          {f}
                        </button>
                      ))}
                    </div>
                  </div>

                  <div style={{ flex: 1, overflowY: 'auto', display: 'flex', flexDirection: 'column', gap: '0.4rem', paddingRight: '0.15rem' }}>
                    {assetHealthExplorer
                      .filter(a => assetFilter === 'ALL' || a.status === assetFilter)
                      .map(item => {
                        let statusColor = 'var(--accent-success)';
                        if (item.status === 'WARNING') statusColor = 'var(--accent-warning)';
                        if (item.status === 'CRITICAL') statusColor = 'var(--accent-danger)';

                        const isSelected = selectedAssetId === item.id;

                        return (
                          <div 
                            key={item.id} 
                            style={{ 
                              border: '1px solid var(--border-color)', 
                              background: isSelected ? 'rgba(0,124,255,0.04)' : 'rgba(255,255,255,0.01)', 
                              borderColor: isSelected ? 'var(--accent-ai)' : 'var(--border-color)',
                              padding: '0.45rem', 
                              borderRadius: '2px', 
                              cursor: 'pointer',
                              fontSize: '0.65rem'
                            }}
                            onClick={() => setSelectedAssetId(item.id)}
                          >
                            <div style={{ display: 'flex', justifyContent: 'space-between', fontWeight: 'bold', marginBottom: '0.2rem' }}>
                              <span style={{ color: 'var(--text-primary)' }}>{item.id} - {item.name}</span>
                              <span style={{ color: statusColor }}>{item.status}</span>
                            </div>
                            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '0.2rem', color: 'var(--text-secondary)' }}>
                              <div>Health: <strong style={{ color: statusColor }}>{item.health}%</strong></div>
                              <div>RUL: <strong style={{ color: 'var(--text-primary)' }}>{item.rul} Days</strong></div>
                              <div>Criticality: <span style={{ color: item.criticality === 'HIGH' ? 'var(--accent-danger)' : 'var(--text-primary)' }}>{item.criticality}</span></div>
                              <div>Hours: <span>{item.hours} hrs</span></div>
                            </div>
                          </div>
                        );
                      })}
                  </div>
                </div>

                {/* Panel 3. Predictive Analytics Engine */}
                <div className="hud-widget" style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem', overflowY: 'auto', background: 'rgba(12,14,18,0.85)' }}>
                  <div className="hud-widget-title">Predictive Failure Analytics</div>
                  
                  <div style={{ background: 'rgba(255,255,255,0.01)', border: '1px solid var(--border-color)', padding: '0.5rem', borderRadius: '2px', fontSize: '0.65rem' }}>
                    <div style={{ fontSize: '0.55rem', color: 'var(--text-disabled)', fontFamily: 'var(--font-mono)' }}>DETECTED ANOMALY VECTOR</div>
                    <strong style={{ fontSize: '0.75rem', color: 'var(--accent-warning)' }}>{assetPrediction.anomaly}</strong>
                  </div>

                  <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '0.5rem' }}>
                    <div className="hud-widget" style={{ padding: '0.45rem', display: 'flex', flexDirection: 'column', gap: '0.15rem' }}>
                      <span style={{ fontSize: '0.5rem', color: 'var(--text-disabled)' }}>FAILURE PROBABILITY</span>
                      <strong style={{ fontSize: '1rem', color: 'var(--accent-danger)' }}>{assetPrediction.probability}%</strong>
                    </div>
                    <div className="hud-widget" style={{ padding: '0.45rem', display: 'flex', flexDirection: 'column', gap: '0.15rem' }}>
                      <span style={{ fontSize: '0.5rem', color: 'var(--text-disabled)' }}>MODEL CONFIDENCE</span>
                      <strong style={{ fontSize: '1rem', color: 'var(--accent-ai)' }}>{assetPrediction.confidence}%</strong>
                    </div>
                  </div>

                  {/* Failure Trend Line graph */}
                  <div className="hud-widget" style={{ padding: '0.45rem', display: 'flex', flexDirection: 'column', gap: '0.25rem' }}>
                    <span style={{ fontSize: '0.55rem', color: 'var(--text-disabled)' }}>HEALTH DEGRADATION TREND</span>
                    <svg width="100%" height="45" style={{ background: 'rgba(0,0,0,0.1)' }}>
                      <path d={`M 0 10 Q 80 ${selectedAssetId === 'TANK-04' ? 38 : 22} 160 ${selectedAssetId === 'TANK-04' ? 42 : 32} T 320 ${selectedAssetId === 'TANK-04' ? 45 : 38}`} fill="none" stroke="var(--accent-danger)" strokeWidth="1.5" />
                      <line x1="0" y1="35" x2="320" y2="35" stroke="var(--border-color)" strokeWidth="0.5" strokeDasharray="3 3" />
                      <text x="5" y="42" fill="var(--text-disabled)" fontSize="6">Threshold</text>
                    </svg>
                  </div>

                  <div style={{ display: 'flex', flexDirection: 'column', gap: '0.35rem', fontSize: '0.65rem' }}>
                    <div className="telemetry-row"><span className="telemetry-label">Predicted Failure Window</span><span className="telemetry-value text-danger" style={{ fontWeight: 'bold' }}>{assetPrediction.rul}</span></div>
                    <div className="telemetry-row"><span className="telemetry-label">Failure Primary Cause</span><span className="telemetry-value">{assetPrediction.cause}</span></div>
                    <div className="telemetry-row"><span className="telemetry-label">Est. Repair Cost</span><span className="telemetry-value text-warning">{assetPrediction.cost}</span></div>
                    <div className="telemetry-row"><span className="telemetry-label">Est. Recovery Downtime</span><span className="telemetry-value">{assetPrediction.downtime}</span></div>
                    <div className="telemetry-row"><span className="telemetry-label">Expected Risk Reduction</span><span className="telemetry-value text-success">{assetPrediction.reduction}</span></div>
                  </div>

                  <div style={{ marginTop: 'auto', borderTop: '1px dashed var(--border-color)', paddingTop: '0.5rem' }}>
                    <div style={{ fontSize: '0.55rem', color: 'var(--text-disabled)', marginBottom: '0.2rem' }}>RECOMMENDED ACTION PLAN:</div>
                    <div style={{ fontSize: '0.65rem', color: 'var(--accent-success)', fontWeight: 'bold' }}>{assetPrediction.action}</div>
                  </div>
                </div>

                {/* Panel 4. Maintenance Planning Board */}
                <div className="hud-widget" style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem', overflowY: 'auto', background: 'rgba(12,14,18,0.85)' }}>
                  <div className="hud-widget-title">Maintenance Planning Board</div>
                  
                  <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
                    {assetPlanningBoard.map((wo, idx) => (
                      <div key={idx} style={{ border: '1px solid var(--border-color)', background: 'rgba(255,255,255,0.01)', padding: '0.45rem', borderRadius: '2px', fontSize: '0.65rem' }}>
                        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', borderBottom: '1px dashed var(--border-color)', paddingBottom: '0.2rem', marginBottom: '0.3rem' }}>
                          <strong style={{ color: 'var(--text-primary)' }}>{wo.wo}</strong>
                          <span className={`badge-status ${wo.priority === 'CRITICAL' ? 'danger' : (wo.priority === 'HIGH' ? 'warning' : 'info')}`} style={{ fontSize: '0.5rem', padding: '0.05rem 0.2rem' }}>
                            {wo.priority}
                          </span>
                        </div>
                        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '0.25rem', color: 'var(--text-secondary)' }}>
                          <div>Engineer: <span style={{ color: 'var(--text-primary)' }}>{wo.engineer}</span></div>
                          <div>Type: <span style={{ color: 'var(--accent-ai)' }}>{wo.type}</span></div>
                          <div>Duration: <span>{wo.duration}</span></div>
                          <div>Approval: <span style={{ color: wo.approval === 'APPROVED' ? 'var(--accent-success)' : 'var(--accent-warning)' }}>{wo.approval}</span></div>
                        </div>
                        <div style={{ marginTop: '0.25rem', color: 'var(--text-disabled)', fontSize: '0.6rem' }}>
                          Parts: {wo.parts}
                        </div>
                        {/* Progress bar */}
                        <div style={{ marginTop: '0.35rem', height: '4px', background: 'rgba(255,255,255,0.05)', borderRadius: '2px', overflow: 'hidden' }}>
                          <div style={{ width: `${wo.progress}%`, height: '100%', backgroundColor: wo.progress === 100 ? 'var(--accent-success)' : 'var(--accent-ai)' }} />
                        </div>
                      </div>
                    ))}
                  </div>
                </div>

              </div>

              {/* ROW 3: Panel 5. Asset Lifecycle Timeline */}
              <div className="hud-widget" style={{ display: 'flex', flexDirection: 'column', gap: '0.4rem', height: '140px', background: 'rgba(12,14,18,0.85)' }}>
                <div className="hud-widget-title" style={{ paddingBottom: '0.25rem', borderBottom: '1px solid var(--border-color)' }}>Asset Lifecycle Timeline History</div>
                <div style={{ flex: 1, overflowY: 'auto', display: 'flex', flexDirection: 'column', gap: '0.35rem' }}>
                  {assetLifecycleTimeline.map((item, idx) => (
                    <div key={idx} style={{ display: 'flex', gap: '1rem', fontSize: '0.65rem', borderBottom: '1px dashed rgba(255,255,255,0.02)', paddingBottom: '0.2rem' }}>
                      <span style={{ color: 'var(--text-disabled)', fontFamily: 'var(--font-mono)', minWidth: '80px' }}>{item.time}</span>
                      <span className="text-ai" style={{ fontWeight: 'bold', minWidth: '100px' }}>{item.type}</span>
                      <span style={{ color: 'var(--text-primary)' }}>{item.message}</span>
                    </div>
                  ))}
                </div>
              </div>

            </div>
          )}

          {/* TAB PANEL 11: REPORTS & ANALYTICS CENTER (Phase 5) */}
          {activeTab === 'reports' && (
            <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem', height: '100%', overflow: 'hidden' }}>
              
              {/* FILTERS TOOLBAR */}
              <div className="hud-widget" style={{ position: 'sticky', top: 0, zIndex: 10, display: 'flex', flexWrap: 'wrap', gap: '1rem', alignItems: 'center', background: 'rgba(12,14,18,0.95)', backdropFilter: 'blur(8px)', padding: '0.6rem 1rem' }}>
                <span style={{ fontSize: '0.65rem', color: 'var(--text-disabled)', fontWeight: 'bold', fontFamily: 'var(--font-mono)' }}>REPORT FILTERS:</span>
                
                <div style={{ display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
                  <span style={{ fontSize: '0.6rem', color: 'var(--text-secondary)' }}>Time:</span>
                  {['24h', '7d', '30d', '90d'].map(t => (
                    <button 
                      key={t} 
                      className="btn-industrial" 
                      style={{ padding: '0.2rem 0.4rem', fontSize: '0.55rem', background: reportTimeFilter === t ? 'rgba(0,124,255,0.08)' : 'var(--surface-color)', borderColor: reportTimeFilter === t ? 'var(--border-active)' : 'var(--border-color)' }}
                      onClick={() => setReportTimeFilter(t)}
                    >
                      {t.toUpperCase()}
                    </button>
                  ))}
                </div>

                <div style={{ display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
                  <span style={{ fontSize: '0.6rem', color: 'var(--text-secondary)' }}>Plant:</span>
                  <select 
                    value={reportPlantFilter}
                    onChange={(e) => setReportPlantFilter(e.target.value)}
                    style={{ background: '#07080a', border: '1px solid var(--border-color)', color: 'var(--text-primary)', fontSize: '0.6rem', padding: '0.15rem 0.4rem', outline: 'none', borderRadius: '2px', fontFamily: 'var(--font-mono)' }}
                  >
                    <option value="CO-LOC_04">CO-LOC_04</option>
                    <option value="CO-LOC_05">CO-LOC_05</option>
                  </select>
                </div>

                <div style={{ display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
                  <span style={{ fontSize: '0.6rem', color: 'var(--text-secondary)' }}>Zone:</span>
                  {['ALL', 'Zone A', 'Zone B', 'Zone C'].map(z => (
                    <button 
                      key={z} 
                      className="btn-industrial" 
                      style={{ padding: '0.2rem 0.4rem', fontSize: '0.55rem', background: reportZoneFilter === z ? 'rgba(0,124,255,0.08)' : 'var(--surface-color)', borderColor: reportZoneFilter === z ? 'var(--border-active)' : 'var(--border-color)' }}
                      onClick={() => setReportZoneFilter(z)}
                    >
                      {z}
                    </button>
                  ))}
                </div>

                <div style={{ display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
                  <span style={{ fontSize: '0.6rem', color: 'var(--text-secondary)' }}>Risk Status:</span>
                  {['ALL', 'CRITICAL', 'WARNING'].map(r => (
                    <button 
                      key={r} 
                      className="btn-industrial" 
                      style={{ padding: '0.2rem 0.4rem', fontSize: '0.55rem', background: reportRiskFilter === r ? 'rgba(0,124,255,0.08)' : 'var(--surface-color)', borderColor: reportRiskFilter === r ? 'var(--border-active)' : 'var(--border-color)' }}
                      onClick={() => setReportRiskFilter(r)}
                    >
                      {r}
                    </button>
                  ))}
                </div>
              </div>

              {/* REPORT GRID */}
              <div style={{ flex: 1, overflowY: 'auto', display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1rem', paddingRight: '0.15rem' }}>
                
                {/* 1. Executive Summary Report */}
                <div className="hud-widget" style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem', background: 'rgba(12,14,18,0.85)' }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                    <strong style={{ fontSize: '0.75rem', color: 'var(--text-primary)' }}>Executive Summary Report</strong>
                    <span className="badge-status success" style={{ fontSize: '0.5rem', padding: '0.05rem 0.25rem' }}>NOMINAL</span>
                  </div>
                  <p style={{ fontSize: '0.65rem', color: 'var(--text-secondary)', lineHeight: '1.3' }}>
                    Summarizes high-level plant safety trends, active personnel counts, and compliance coverage coefficients over the selected window.
                  </p>
                  
                  {/* Recharts Area Chart */}
                  <div style={{ width: '100%', height: '80px', marginTop: '0.25rem' }}>
                    <ResponsiveContainer width="100%" height="100%">
                      <AreaChart data={[
                        { name: 'Mon', score: 98 },
                        { name: 'Tue', score: 97 },
                        { name: 'Wed', score: 99 },
                        { name: 'Thu', score: 96 },
                        { name: 'Fri', score: 98 },
                        { name: 'Sat', score: 99 },
                        { name: 'Sun', score: 98 }
                      ]} margin={{ top: 5, right: 5, left: -25, bottom: 5 }}>
                        <XAxis dataKey="name" stroke="var(--text-disabled)" fontSize={8} />
                        <YAxis stroke="var(--text-disabled)" fontSize={8} domain={[90, 100]} />
                        <Tooltip contentStyle={{ background: '#0c0e12', border: '1px solid var(--border-color)', fontSize: '0.6rem', color: '#fff' }} />
                        <Area type="monotone" dataKey="score" stroke="var(--accent-success)" fill="rgba(16,185,129,0.06)" />
                      </AreaChart>
                    </ResponsiveContainer>
                  </div>

                  <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.65rem', marginTop: '0.25rem' }}>
                    <div>Avg Health Coefficient: <strong className="text-success">98.2%</strong></div>
                    <div>Downtime Logged: <strong className="text-warning">42 mins</strong></div>
                  </div>

                  <div style={{ display: 'flex', gap: '0.25rem', marginTop: 'auto', paddingTop: '0.4rem' }}>
                    <button className="btn-industrial" style={{ flex: 1, padding: '0.2rem', fontSize: '0.55rem' }} onClick={() => alert('Exporting Executive Summary Report as PDF...')}>PDF</button>
                    <button className="btn-industrial" style={{ flex: 1, padding: '0.2rem', fontSize: '0.55rem' }} onClick={() => alert('Exporting Executive Summary Report as Excel...')}>Excel</button>
                    <button className="btn-industrial" style={{ flex: 1, padding: '0.2rem', fontSize: '0.55rem' }} onClick={() => alert('Exporting Executive Summary Report as CSV...')}>CSV</button>
                    <button className="btn-industrial" style={{ flex: 1, padding: '0.2rem', fontSize: '0.55rem' }} onClick={() => window.print()}>Print</button>
                  </div>
                </div>

                {/* 2. Incident & Alarms Report */}
                <div className="hud-widget" style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem', background: 'rgba(12,14,18,0.85)' }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                    <strong style={{ fontSize: '0.75rem', color: 'var(--text-primary)' }}>Incident & Alarms Report</strong>
                    <span className="badge-status danger" style={{ fontSize: '0.5rem', padding: '0.05rem 0.25rem' }}>CRITICAL</span>
                  </div>
                  <p style={{ fontSize: '0.65rem', color: 'var(--text-secondary)', lineHeight: '1.3' }}>
                    Analyzes alarm frequency distribution across all sectors. High density alarms registered in Sector C core.
                  </p>
                  
                  {/* Recharts Bar Chart */}
                  <div style={{ width: '100%', height: '80px', marginTop: '0.25rem' }}>
                    <ResponsiveContainer width="100%" height="100%">
                      <BarChart data={[
                        { name: 'Sec A', alarms: 2 },
                        { name: 'Sec B', alarms: 6 },
                        { name: 'Sec C', alarms: 14 },
                        { name: 'Sec D', alarms: 1 }
                      ]} margin={{ top: 5, right: 5, left: -25, bottom: 5 }}>
                        <XAxis dataKey="name" stroke="var(--text-disabled)" fontSize={8} />
                        <YAxis stroke="var(--text-disabled)" fontSize={8} />
                        <Bar dataKey="alarms" fill="var(--accent-danger)" />
                      </BarChart>
                    </ResponsiveContainer>
                  </div>

                  <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.65rem', marginTop: '0.25rem' }}>
                    <div>Active alarms: <strong className="text-danger">2 Active</strong></div>
                    <div>Mean Time to Resolve: <strong className="text-success">14.2 mins</strong></div>
                  </div>

                  <div style={{ display: 'flex', gap: '0.25rem', marginTop: 'auto', paddingTop: '0.4rem' }}>
                    <button className="btn-industrial" style={{ flex: 1, padding: '0.2rem', fontSize: '0.55rem' }} onClick={() => alert('Exporting Incident Report as PDF...')}>PDF</button>
                    <button className="btn-industrial" style={{ flex: 1, padding: '0.2rem', fontSize: '0.55rem' }} onClick={() => alert('Exporting Incident Report as Excel...')}>Excel</button>
                    <button className="btn-industrial" style={{ flex: 1, padding: '0.2rem', fontSize: '0.55rem' }} onClick={() => alert('Exporting Incident Report as CSV...')}>CSV</button>
                    <button className="btn-industrial" style={{ flex: 1, padding: '0.2rem', fontSize: '0.55rem' }} onClick={() => window.print()}>Print</button>
                  </div>
                </div>

                {/* 3. Maintenance Performance Report */}
                <div className="hud-widget" style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem', background: 'rgba(12,14,18,0.85)' }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                    <strong style={{ fontSize: '0.75rem', color: 'var(--text-primary)' }}>Maintenance Performance Report</strong>
                    <span className="badge-status warning" style={{ fontSize: '0.5rem', padding: '0.05rem 0.25rem' }}>WARNING</span>
                  </div>
                  <p style={{ fontSize: '0.65rem', color: 'var(--text-secondary)', lineHeight: '1.3' }}>
                    Tracks scheduled preventive work orders vs emergency corrective interventions and parts inventory readiness.
                  </p>
                  
                  {/* Recharts Bar Chart */}
                  <div style={{ width: '100%', height: '80px', marginTop: '0.25rem' }}>
                    <ResponsiveContainer width="100%" height="100%">
                      <BarChart data={[
                        { name: 'Prev', count: 18 },
                        { name: 'Correct', count: 5 },
                        { name: 'Predict', count: 12 }
                      ]} margin={{ top: 5, right: 5, left: -25, bottom: 5 }}>
                        <XAxis dataKey="name" stroke="var(--text-disabled)" fontSize={8} />
                        <YAxis stroke="var(--text-disabled)" fontSize={8} />
                        <Bar dataKey="count" fill="var(--accent-ai)" />
                      </BarChart>
                    </ResponsiveContainer>
                  </div>

                  <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.65rem', marginTop: '0.25rem' }}>
                    <div>Completed WOs: <strong className="text-success">88%</strong></div>
                    <div>Pending approvals: <strong className="text-warning">3 Orders</strong></div>
                  </div>

                  <div style={{ display: 'flex', gap: '0.25rem', marginTop: 'auto', paddingTop: '0.4rem' }}>
                    <button className="btn-industrial" style={{ flex: 1, padding: '0.2rem', fontSize: '0.55rem' }} onClick={() => alert('Exporting Maintenance Report as PDF...')}>PDF</button>
                    <button className="btn-industrial" style={{ flex: 1, padding: '0.2rem', fontSize: '0.55rem' }} onClick={() => alert('Exporting Maintenance Report as Excel...')}>Excel</button>
                    <button className="btn-industrial" style={{ flex: 1, padding: '0.2rem', fontSize: '0.55rem' }} onClick={() => alert('Exporting Maintenance Report as CSV...')}>CSV</button>
                    <button className="btn-industrial" style={{ flex: 1, padding: '0.2rem', fontSize: '0.55rem' }} onClick={() => window.print()}>Print</button>
                  </div>
                </div>

                {/* 4. Standards Compliance Report */}
                <div className="hud-widget" style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem', background: 'rgba(12,14,18,0.85)' }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                    <strong style={{ fontSize: '0.75rem', color: 'var(--text-primary)' }}>Standards Compliance Report</strong>
                    <span className="badge-status success" style={{ fontSize: '0.5rem', padding: '0.05rem 0.25rem' }}>NOMINAL</span>
                  </div>
                  <p style={{ fontSize: '0.65rem', color: 'var(--text-secondary)', lineHeight: '1.3' }}>
                    Monitors adherence coefficient to international standards (OSHA 1910.119, OISD 105) and internal safety policies.
                  </p>
                  
                  {/* Recharts Area Chart */}
                  <div style={{ width: '100%', height: '80px', marginTop: '0.25rem' }}>
                    <ResponsiveContainer width="100%" height="100%">
                      <AreaChart data={[
                        { name: 'W1', compliance: 99.8 },
                        { name: 'W2', compliance: 99.9 },
                        { name: 'W3', compliance: 99.7 },
                        { name: 'W4', compliance: 99.9 }
                      ]} margin={{ top: 5, right: 5, left: -25, bottom: 5 }}>
                        <XAxis dataKey="name" stroke="var(--text-disabled)" fontSize={8} />
                        <YAxis stroke="var(--text-disabled)" fontSize={8} domain={[99, 100]} />
                        <Area type="monotone" dataKey="compliance" stroke="var(--accent-success)" fill="rgba(16,185,129,0.06)" />
                      </AreaChart>
                    </ResponsiveContainer>
                  </div>

                  <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.65rem', marginTop: '0.25rem' }}>
                    <div>OSHA Compliance: <strong className="text-success">99.98%</strong></div>
                    <div>Audits Passed: <strong className="text-success">12 / 12</strong></div>
                  </div>

                  <div style={{ display: 'flex', gap: '0.25rem', marginTop: 'auto', paddingTop: '0.4rem' }}>
                    <button className="btn-industrial" style={{ flex: 1, padding: '0.2rem', fontSize: '0.55rem' }} onClick={() => alert('Exporting Compliance Report as PDF...')}>PDF</button>
                    <button className="btn-industrial" style={{ flex: 1, padding: '0.2rem', fontSize: '0.55rem' }} onClick={() => alert('Exporting Compliance Report as Excel...')}>Excel</button>
                    <button className="btn-industrial" style={{ flex: 1, padding: '0.2rem', fontSize: '0.55rem' }} onClick={() => alert('Exporting Compliance Report as CSV...')}>CSV</button>
                    <button className="btn-industrial" style={{ flex: 1, padding: '0.2rem', fontSize: '0.55rem' }} onClick={() => window.print()}>Print</button>
                  </div>
                </div>

                {/* 5. Safety Intelligence Report */}
                <div className="hud-widget" style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem', background: 'rgba(12,14,18,0.85)' }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                    <strong style={{ fontSize: '0.75rem', color: 'var(--text-primary)' }}>Safety Intelligence Report</strong>
                    <span className="badge-status success" style={{ fontSize: '0.5rem', padding: '0.05rem 0.25rem' }}>NOMINAL</span>
                  </div>
                  <p style={{ fontSize: '0.65rem', color: 'var(--text-secondary)', lineHeight: '1.3' }}>
                    Logs risk scores, zone geofence occupancy indices, and active hazard parameters tracked by AI agents.
                  </p>
                  
                  {/* Recharts Line Chart */}
                  <div style={{ width: '100%', height: '80px', marginTop: '0.25rem' }}>
                    <ResponsiveContainer width="100%" height="100%">
                      <LineChart data={[
                        { name: 'Mon', risk: 1.4 },
                        { name: 'Tue', risk: 1.3 },
                        { name: 'Wed', risk: 1.5 },
                        { name: 'Thu', risk: 1.2 },
                        { name: 'Fri', risk: 1.4 }
                      ]} margin={{ top: 5, right: 5, left: -25, bottom: 5 }}>
                        <XAxis dataKey="name" stroke="var(--text-disabled)" fontSize={8} />
                        <YAxis stroke="var(--text-disabled)" fontSize={8} />
                        <Line type="monotone" dataKey="risk" stroke="var(--accent-ai)" strokeWidth={1.5} dot={false} />
                      </LineChart>
                    </ResponsiveContainer>
                  </div>

                  <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.65rem', marginTop: '0.25rem' }}>
                    <div>Mean Risk Score: <strong className="text-ai">1.41%</strong></div>
                    <div>Safe hours: <strong className="text-success">4,200 hrs</strong></div>
                  </div>

                  <div style={{ display: 'flex', gap: '0.25rem', marginTop: 'auto', paddingTop: '0.4rem' }}>
                    <button className="btn-industrial" style={{ flex: 1, padding: '0.2rem', fontSize: '0.55rem' }} onClick={() => alert('Exporting Safety Report as PDF...')}>PDF</button>
                    <button className="btn-industrial" style={{ flex: 1, padding: '0.2rem', fontSize: '0.55rem' }} onClick={() => alert('Exporting Safety Report as Excel...')}>Excel</button>
                    <button className="btn-industrial" style={{ flex: 1, padding: '0.2rem', fontSize: '0.55rem' }} onClick={() => alert('Exporting Safety Report as CSV...')}>CSV</button>
                    <button className="btn-industrial" style={{ flex: 1, padding: '0.2rem', fontSize: '0.55rem' }} onClick={() => window.print()}>Print</button>
                  </div>
                </div>

                {/* 6. AI Prediction & RUL Report */}
                <div className="hud-widget" style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem', background: 'rgba(12,14,18,0.85)' }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                    <strong style={{ fontSize: '0.75rem', color: 'var(--text-primary)' }}>AI Predictions & RUL Report</strong>
                    <span className="badge-status warning" style={{ fontSize: '0.5rem', padding: '0.05rem 0.25rem' }}>WARNING</span>
                  </div>
                  <p style={{ fontSize: '0.65rem', color: 'var(--text-secondary)', lineHeight: '1.3' }}>
                    Tracks failure probability vectors, remaining useful life estimates, and recommended prescriptive actions.
                  </p>
                  
                  {/* Recharts Line Chart */}
                  <div style={{ width: '100%', height: '80px', marginTop: '0.25rem' }}>
                    <ResponsiveContainer width="100%" height="100%">
                      <LineChart data={[
                        { name: 'Mon', rul: 94 },
                        { name: 'Tue', rul: 93 },
                        { name: 'Wed', rul: 92 },
                        { name: 'Thu', rul: 92 },
                        { name: 'Fri', rul: 92 }
                      ]} margin={{ top: 5, right: 5, left: -25, bottom: 5 }}>
                        <XAxis dataKey="name" stroke="var(--text-disabled)" fontSize={8} />
                        <YAxis stroke="var(--text-disabled)" fontSize={8} domain={[90, 100]} />
                        <Line type="monotone" dataKey="rul" stroke="var(--accent-warning)" strokeWidth={1.5} dot={false} />
                      </LineChart>
                    </ResponsiveContainer>
                  </div>

                  <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.65rem', marginTop: '0.25rem' }}>
                    <div>Mean Prediction accuracy: <strong className="text-ai">99.2%</strong></div>
                    <div>Critical warnings flag: <strong className="text-danger">1 Device</strong></div>
                  </div>

                  <div style={{ display: 'flex', gap: '0.25rem', marginTop: 'auto', paddingTop: '0.4rem' }}>
                    <button className="btn-industrial" style={{ flex: 1, padding: '0.2rem', fontSize: '0.55rem' }} onClick={() => alert('Exporting AI Prediction Report as PDF...')}>PDF</button>
                    <button className="btn-industrial" style={{ flex: 1, padding: '0.2rem', fontSize: '0.55rem' }} onClick={() => alert('Exporting AI Prediction Report as Excel...')}>Excel</button>
                    <button className="btn-industrial" style={{ flex: 1, padding: '0.2rem', fontSize: '0.55rem' }} onClick={() => alert('Exporting AI Prediction Report as CSV...')}>CSV</button>
                    <button className="btn-industrial" style={{ flex: 1, padding: '0.2rem', fontSize: '0.55rem' }} onClick={() => window.print()}>Print</button>
                  </div>
                </div>

              </div>

            </div>
          )}

          {/* TAB PANEL 12: ENTERPRISE ADMINISTRATION & SYSTEM CONFIGURATION CENTER (Phase 5) */}
          {activeTab === 'admin' && (
            <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem', height: '100%', overflow: 'hidden' }}>
              
              {/* SECTION 7: HEADER BANNER */}
              <div className="hud-widget" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', background: 'rgba(12,14,18,0.9)', padding: '0.6rem 1rem' }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: '1.5rem' }}>
                  <div>
                    <div style={{ fontSize: '0.55rem', color: 'var(--text-disabled)', fontFamily: 'var(--font-mono)' }}>SYSTEM STATUS</div>
                    <strong style={{ fontSize: '0.85rem', color: 'var(--accent-success)', fontFamily: 'var(--font-mono)' }}>NOMINAL (HEALTHY)</strong>
                  </div>
                  <div>
                    <div style={{ fontSize: '0.55rem', color: 'var(--text-disabled)', fontFamily: 'var(--font-mono)' }}>CURRENT USER</div>
                    <strong style={{ fontSize: '0.8rem', color: 'var(--text-primary)' }}>{user?.username || 'R. Madhu'}</strong>
                  </div>
                  <div>
                    <div style={{ fontSize: '0.55rem', color: 'var(--text-disabled)', fontFamily: 'var(--font-mono)' }}>ROLE</div>
                    <span className="badge-status warning" style={{ fontSize: '0.55rem', padding: '0.05rem 0.25rem' }}>{user?.role || 'Administrator'}</span>
                  </div>
                  <div>
                    <div style={{ fontSize: '0.55rem', color: 'var(--text-disabled)', fontFamily: 'var(--font-mono)' }}>PLANT</div>
                    <strong style={{ fontSize: '0.8rem', color: 'var(--text-primary)', fontFamily: 'var(--font-mono)' }}>CO-LOC_04</strong>
                  </div>
                  <div>
                    <div style={{ fontSize: '0.55rem', color: 'var(--text-disabled)', fontFamily: 'var(--font-mono)' }}>BACKEND CONNECTION</div>
                    <strong style={{ fontSize: '0.8rem', color: backendStatus === 'Connected' ? 'var(--accent-success)' : 'var(--accent-warning)', fontFamily: 'var(--font-mono)' }}>
                      {backendStatus === 'Connected' ? 'CONNECTED' : 'OFFLINE (CACHED)'}
                    </strong>
                  </div>
                  <div>
                    <div style={{ fontSize: '0.55rem', color: 'var(--text-disabled)', fontFamily: 'var(--font-mono)' }}>MODEL VERSION</div>
                    <strong style={{ fontSize: '0.8rem', color: 'var(--accent-ai)', fontFamily: 'var(--font-mono)' }}>ResNet-Argus-v2.9</strong>
                  </div>
                </div>

                <button 
                  className="btn-industrial" 
                  style={{ padding: '0.35rem 0.75rem', fontSize: '0.65rem', borderColor: 'var(--accent-ai)' }}
                  onClick={() => alert('Triggered cluster system sync... All services nominal.')}
                >
                  <RefreshCw size={12} style={{ marginRight: '0.3rem', display: 'inline' }} />
                  SYNC CONFIGURATION
                </button>
              </div>

              {/* MAIN SCROLLABLE DASHBOARD VIEW */}
              <div style={{ flex: 1, overflowY: 'auto', display: 'flex', flexDirection: 'column', gap: '1rem', paddingRight: '0.15rem' }}>
                
                {/* ROW 1: USER & ROLE MANAGEMENT TABLE */}
                <div className="hud-widget" style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem', background: 'rgba(12,14,18,0.85)' }}>
                  <div className="hud-widget-title">1. User & Role Management</div>
                  
                  <div style={{ overflowX: 'auto' }}>
                    <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '0.65rem', textAlign: 'left' }}>
                      <thead>
                        <tr style={{ borderBottom: '1px solid var(--border-color)', color: 'var(--text-disabled)', fontFamily: 'var(--font-mono)', fontSize: '0.55rem' }}>
                          <th style={{ padding: '0.4rem' }}>NAME</th>
                          <th style={{ padding: '0.4rem' }}>ROLE</th>
                          <th style={{ padding: '0.4rem' }}>SHIFT</th>
                          <th style={{ padding: '0.4rem' }}>STATUS</th>
                          <th style={{ padding: '0.4rem' }}>LAST ACTIVITY</th>
                          <th style={{ padding: '0.4rem' }}>ASSIGNED PLANT</th>
                          <th style={{ padding: '0.4rem' }}>PERMISSIONS SUMMARY</th>
                          <th style={{ padding: '0.4rem', textAlign: 'right' }}>ACTIONS</th>
                        </tr>
                      </thead>
                      <tbody>
                        {adminUsers.map((usr) => (
                          <tr key={usr.id} style={{ borderBottom: '1px dashed rgba(255,255,255,0.03)' }}>
                            <td style={{ padding: '0.45rem', fontWeight: 'bold', color: 'var(--text-primary)' }}>{usr.name}</td>
                            <td style={{ padding: '0.45rem' }}>
                              <span className="badge-status" style={{ fontSize: '0.5rem', padding: '0.05rem 0.2rem', borderColor: usr.role === 'Administrator' ? 'var(--accent-danger)' : 'var(--border-color)' }}>
                                {usr.role}
                              </span>
                            </td>
                            <td style={{ padding: '0.45rem', color: 'var(--text-secondary)' }}>{usr.shift}</td>
                            <td style={{ padding: '0.45rem' }}>
                              <span style={{ color: usr.status === 'Online' ? 'var(--accent-success)' : 'var(--text-disabled)', fontWeight: 'bold' }}>
                                ● {usr.status}
                              </span>
                            </td>
                            <td style={{ padding: '0.45rem', fontFamily: 'var(--font-mono)', color: 'var(--text-secondary)' }}>{usr.lastActive}</td>
                            <td style={{ padding: '0.45rem', fontFamily: 'var(--font-mono)' }}>{usr.plant}</td>
                            <td style={{ padding: '0.45rem', color: 'var(--text-secondary)', fontSize: '0.6rem' }}>{usr.permissions}</td>
                            <td style={{ padding: '0.45rem', textAlign: 'right' }}>
                              <div style={{ display: 'flex', gap: '0.2rem', justifyContent: 'flex-end' }}>
                                <button className="btn-industrial" style={{ padding: '0.15rem 0.35rem', fontSize: '0.5rem' }} onClick={() => alert(`Editing user ${usr.name}`)}>Edit</button>
                                <button className="btn-industrial" style={{ padding: '0.15rem 0.35rem', fontSize: '0.5rem', color: 'var(--accent-warning)' }} onClick={() => alert(`Disabling access for ${usr.name}`)}>Disable</button>
                                <button className="btn-industrial" style={{ padding: '0.15rem 0.35rem', fontSize: '0.5rem', color: 'var(--accent-danger)' }} onClick={() => alert(`Reset access token for ${usr.name}`)}>Reset Access</button>
                              </div>
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                </div>

                {/* ROW 2: SPLIT COLUMNS (CONFIGURATIONS & MODEL MANAGEMENT) */}
                <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1rem' }}>
                  
                  {/* 2. SYSTEM CONFIGURATION CARDS */}
                  <div className="hud-widget" style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem', background: 'rgba(12,14,18,0.85)' }}>
                    <div className="hud-widget-title">2. System Configuration</div>
                    
                    <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '0.5rem' }}>
                      {adminConfigs.map((cfg, idx) => (
                        <div key={idx} style={{ border: '1px solid var(--border-color)', background: 'rgba(255,255,255,0.01)', padding: '0.45rem', borderRadius: '2px', fontSize: '0.65rem' }}>
                          <div style={{ fontSize: '0.55rem', color: 'var(--text-disabled)', fontFamily: 'var(--font-mono)' }}>{cfg.key.toUpperCase()}</div>
                          <strong style={{ color: 'var(--text-primary)', display: 'block', margin: '0.15rem 0' }}>{cfg.label}</strong>
                          
                          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', margin: '0.35rem 0' }}>
                            <div>
                              <span style={{ fontSize: '0.55rem', color: 'var(--text-secondary)' }}>Current: </span>
                              <strong className="text-ai" style={{ fontSize: '0.75rem', fontFamily: 'var(--font-mono)' }}>{cfg.val}</strong>
                            </div>
                            <button 
                              className="btn-industrial" 
                              style={{ padding: '0.1rem 0.3rem', fontSize: '0.5rem' }}
                              onClick={() => {
                                const newVal = prompt(`Update ${cfg.label}:`, cfg.val);
                                if (newVal) {
                                  setAdminConfigs(prev => prev.map(item => item.key === cfg.key ? { ...item, val: newVal, modified: 'Just Now', by: user?.username || 'Administrator' } : item));
                                  apiService.updateAdminConfig({ key: cfg.key, value: newVal }).catch(() => {});
                                }
                              }}
                            >
                              Edit Value
                            </button>
                          </div>

                          <div style={{ fontSize: '0.55rem', color: 'var(--text-disabled)', borderTop: '1px dashed rgba(255,255,255,0.03)', paddingTop: '0.2rem', display: 'flex', justifyContent: 'space-between' }}>
                            <span>Default: {cfg.defaultVal}</span>
                            <span>Mod: {cfg.modified} ({cfg.by})</span>
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>

                  {/* 3. MODEL MANAGEMENT */}
                  <div className="hud-widget" style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem', background: 'rgba(12,14,18,0.85)' }}>
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                      <div className="hud-widget-title" style={{ margin: 0, padding: 0, border: 'none' }}>3. Model Management</div>
                      <button 
                        className="btn-industrial" 
                        style={{ padding: '0.2rem 0.5rem', fontSize: '0.55rem', borderColor: 'var(--accent-ai)' }}
                        onClick={() => {
                          alert('Deploying new model version container to inference cluster...');
                          apiService.deployAdminModel({ model: 'Risk Engine', version: 'v3.0.0' }).catch(() => {});
                        }}
                      >
                        Deploy New Version
                      </button>
                    </div>

                    <div style={{ display: 'flex', flexDirection: 'column', gap: '0.45rem' }}>
                      {adminModels.map((mdl, idx) => (
                        <div key={idx} style={{ border: '1px solid var(--border-color)', background: 'rgba(255,255,255,0.01)', padding: '0.45rem', borderRadius: '2px', fontSize: '0.65rem' }}>
                          <div style={{ display: 'flex', justifyContent: 'space-between', fontWeight: 'bold', marginBottom: '0.2rem' }}>
                            <span style={{ color: 'var(--text-primary)' }}>{mdl.name}</span>
                            <span className="badge-status success" style={{ fontSize: '0.5rem', padding: '0.05rem 0.2rem' }}>{mdl.status}</span>
                          </div>
                          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: '0.2rem', color: 'var(--text-secondary)', fontSize: '0.6rem' }}>
                            <div>Version: <strong style={{ color: 'var(--text-primary)' }}>{mdl.version}</strong></div>
                            <div>Accuracy: <strong className="text-success">{mdl.accuracy}</strong></div>
                            <div>Latency: <strong className="text-ai">{mdl.latency}</strong></div>
                            <div>GPU Usage: <span>{mdl.gpu}</span></div>
                          </div>
                          <div style={{ fontSize: '0.55rem', color: 'var(--text-disabled)', marginTop: '0.2rem' }}>
                            Deployed on: {mdl.deployed}
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>

                </div>

                {/* ROW 3: SPLIT COLUMNS (CONNECTED SERVICES & AUDIT LOGS) */}
                <div style={{ display: 'grid', gridTemplateColumns: '1fr 1.3fr', gap: '1rem' }}>
                  
                  {/* 4. CONNECTED SERVICES HEALTH CARDS */}
                  <div className="hud-widget" style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem', background: 'rgba(12,14,18,0.85)' }}>
                    <div className="hud-widget-title">4. Connected Services Health</div>
                    
                    <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '0.45rem' }}>
                      {adminServices.map((srv, idx) => (
                        <div key={idx} style={{ border: '1px solid var(--border-color)', background: 'rgba(255,255,255,0.01)', padding: '0.45rem', borderRadius: '2px', fontSize: '0.65rem' }}>
                          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.25rem' }}>
                            <strong style={{ color: 'var(--text-primary)', fontSize: '0.65rem' }}>{srv.name}</strong>
                            <span style={{ color: 'var(--accent-success)', fontSize: '0.55rem', fontWeight: 'bold' }}>● {srv.status}</span>
                          </div>
                          <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.6rem', color: 'var(--text-secondary)' }}>
                            <span>Latency: <strong className="text-ai">{srv.latency}</strong></span>
                            <span>Health: <strong className="text-success">{srv.health}%</strong></span>
                            <span>Uptime: {srv.uptime}</span>
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>

                  {/* 5. AUDIT LOGS */}
                  <div className="hud-widget" style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem', background: 'rgba(12,14,18,0.85)' }}>
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                      <div className="hud-widget-title" style={{ margin: 0, padding: 0, border: 'none' }}>5. System Audit Logs</div>
                      
                      {/* Audit Filters */}
                      <div style={{ display: 'flex', gap: '0.3rem' }}>
                        <select 
                          value={auditUserFilter} 
                          onChange={(e) => setAuditUserFilter(e.target.value)}
                          style={{ background: '#07080a', border: '1px solid var(--border-color)', color: 'var(--text-primary)', fontSize: '0.55rem', padding: '0.1rem 0.25rem', outline: 'none', borderRadius: '2px' }}
                        >
                          <option value="ALL">All Users</option>
                          <option value="R. Madhu">R. Madhu</option>
                          <option value="S. Vance">S. Vance</option>
                          <option value="System">System</option>
                        </select>

                        <select 
                          value={auditActionFilter} 
                          onChange={(e) => setAuditActionFilter(e.target.value)}
                          style={{ background: '#07080a', border: '1px solid var(--border-color)', color: 'var(--text-primary)', fontSize: '0.55rem', padding: '0.1rem 0.25rem', outline: 'none', borderRadius: '2px' }}
                        >
                          <option value="ALL">All Actions</option>
                          <option value="Configuration Change">Config Change</option>
                          <option value="Model Deployment">Model Deploy</option>
                          <option value="Alarm Acknowledged">Alarm Ack</option>
                        </select>
                      </div>
                    </div>

                    <div style={{ flex: 1, overflowY: 'auto', display: 'flex', flexDirection: 'column', gap: '0.35rem', maxHeight: '180px' }}>
                      {adminAudits
                        .filter(a => auditUserFilter === 'ALL' || a.user === auditUserFilter)
                        .filter(a => auditActionFilter === 'ALL' || a.action === auditActionFilter)
                        .map((aud) => (
                          <div key={aud.id} style={{ display: 'flex', gap: '0.75rem', fontSize: '0.65rem', borderBottom: '1px dashed rgba(255,255,255,0.02)', paddingBottom: '0.2rem' }}>
                            <span style={{ color: 'var(--text-disabled)', fontFamily: 'var(--font-mono)', minWidth: '60px' }}>{aud.timestamp}</span>
                            <span className="text-ai" style={{ fontWeight: 'bold', minWidth: '70px' }}>{aud.user}</span>
                            <span style={{ color: 'var(--accent-warning)', minWidth: '110px' }}>[{aud.action}]</span>
                            <span style={{ color: 'var(--text-primary)' }}>{aud.detail}</span>
                          </div>
                        ))}
                    </div>
                  </div>

                </div>

                {/* ROW 4: 6. LICENSE & PLATFORM INFO */}
                <div className="hud-widget" style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem', background: 'rgba(12,14,18,0.85)' }}>
                  <div className="hud-widget-title">6. License & Platform Architecture Info</div>
                  
                  <div style={{ display: 'grid', gridTemplateColumns: 'repeat(9, 1fr)', gap: '0.5rem' }}>
                    {[
                      { label: 'PLATFORM VERSION', val: 'v2.4.0-ENT' },
                      { label: 'BUILD NUMBER', val: '#8942-PROD' },
                      { label: 'ENVIRONMENT', val: 'CO-LOC_04' },
                      { label: 'LICENSE TYPE', val: 'Enterprise Site' },
                      { label: 'API VERSION', val: 'v1.9.2' },
                      { label: 'DATABASE VERSION', val: 'PostgreSQL 16' },
                      { label: 'FRONTEND VERSION', val: 'v2.4.0' },
                      { label: 'BACKEND VERSION', val: 'FastAPI 0.110' },
                      { label: 'STREAMING VERSION', val: 'Kafka 3.7' }
                    ].map((info, idx) => (
                      <div key={idx} style={{ border: '1px solid var(--border-color)', background: 'rgba(255,255,255,0.01)', padding: '0.35rem', borderRadius: '2px' }}>
                        <div style={{ fontSize: '0.45rem', color: 'var(--text-disabled)', fontFamily: 'var(--font-mono)' }}>{info.label}</div>
                        <strong style={{ fontSize: '0.65rem', color: 'var(--text-primary)', fontFamily: 'var(--font-mono)' }}>{info.val}</strong>
                      </div>
                    ))}
                  </div>
                </div>

              </div>

            </div>
          )}

        </main>

        {/* ====================================================================
           RIGHT SIDEBAR (LIVE ALERTS AND SYSTEMS HIGHLIGHTS)
           ==================================================================== */}
        <aside className="dashboard-sidebar-panel" style={{ width: '280px', overflowY: 'auto', overscrollBehavior: 'contain' }}>
          
          {activeTab === 'twin' ? (
            /* Digital twin context is rendered directly inside center main split layout */
            <div className="hud-widget" style={{ flex: 1, display: 'flex', flexDirection: 'column', gap: '0.75rem', background: 'rgba(12, 14, 18, 0.85)', overflowY: 'auto', overscrollBehavior: 'contain' }}>
              <div className="hud-widget-title" style={{ position: 'sticky', top: 0, zIndex: 10, background: 'rgba(12, 14, 18, 0.95)', backdropFilter: 'blur(8px)', paddingTop: '0.2rem' }}>Active Personnel</div>
              <div style={{ flex: 1, overflowY: 'auto', overscrollBehavior: 'contain', display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
                {workers.map(w => (
                  <div 
                    key={w.id} 
                    className={`dashboard-alert-item`} 
                    style={{ padding: '0.5rem 0.75rem', cursor: 'pointer', borderLeft: '2px solid var(--accent-success)', display: 'flex', flexDirection: 'column', gap: '0.15rem', backgroundColor: selectedContext?.id === w.id ? 'rgba(0,124,255,0.05)' : 'transparent' }}
                    onClick={() => handleSelectContext('worker', w.id, w)}
                  >
                    <div style={{ display: 'flex', justifyContent: 'space-between', fontWeight: 600 }}>
                      <span>{w.name}</span>
                      <span className="text-secondary" style={{ fontSize: '0.65rem' }}>{w.role}</span>
                    </div>
                    <div style={{ fontSize: '0.65rem', color: 'var(--text-secondary)' }}>Zone: {w.zone} | {w.device}</div>
                  </div>
                ))}
              </div>
            </div>
          ) : activeTab === 'investigate' ? (
            /* Context details panel specifically synchronized on investigation tab */
            <div className="hud-widget" style={{ flex: 1, display: 'flex', flexDirection: 'column', background: 'rgba(12, 14, 18, 0.85)', overflowY: 'auto', overscrollBehavior: 'contain' }}>
              <div className="hud-widget-title" style={{ position: 'sticky', top: 0, zIndex: 10, background: 'rgba(12, 14, 18, 0.95)', backdropFilter: 'blur(8px)', paddingTop: '0.2rem' }}>Forensic Context Inspector</div>
              {renderContextInspector()}
            </div>
          ) : (
            <>
              {/* Live Alerts (Overview / Predictions / Heatmaps) */}
              <div className="hud-widget" style={{ flex: 1, display: 'flex', flexDirection: 'column', overflowY: 'auto', overscrollBehavior: 'contain' }}>
                <div className="hud-widget-title" style={{ position: 'sticky', top: 0, zIndex: 10, background: 'rgba(12, 14, 18, 0.95)', backdropFilter: 'blur(8px)', borderBottom: '1px solid var(--border-color)', paddingBottom: '0.5rem', marginBottom: '1rem', paddingTop: '0.2rem' }}>
                  <span>ACTIVE WARNING ALERTS ({alerts.filter(a => !a.ack).length})</span>
                </div>
                
                <div style={{ flex: 1, overflowY: 'auto', paddingRight: '0.25rem' }}>
                  {alerts.map((alert) => (
                    <div 
                      key={alert.id} 
                      className={`dashboard-alert-item ${alert.ack ? 'acknowledged' : ''}`} 
                      style={{ flexDirection: 'column', gap: '0.4rem', alignItems: 'flex-start', padding: '0.6rem 0.8rem', cursor: 'pointer', borderColor: selectedContext?.id === alert.id ? 'var(--border-active)' : 'var(--border-color)' }}
                      onClick={() => {
                        const matchRisk = risks.find(r => r.id === alert.id);
                        if (matchRisk) handleSelectContext('risk', alert.id, matchRisk);
                      }}
                    >
                      <div style={{ display: 'flex', justifyContent: 'space-between', width: '100%', alignItems: 'center' }}>
                        <span className={`badge-status ${alert.status === 'CRITICAL' ? 'danger' : alert.status === 'WARNING' ? 'warning' : ''}`} style={{ fontSize: '0.6rem', padding: '0.1rem 0.35rem' }}>
                          {alert.status}
                        </span>
                        <div style={{ display: 'flex', gap: '0.5rem', alignItems: 'center' }}>
                          <button 
                            className="text-ai"
                            style={{ background: 'none', border: 'none', cursor: 'pointer', fontFamily: 'var(--font-mono)', fontSize: '0.65rem' }}
                            onClick={(e) => {
                              e.stopPropagation();
                              handleOpenInvestigation('risk', alert.id);
                            }}
                          >
                            [INVESTIGATE]
                          </button>
                          <button 
                            style={{ background: 'none', border: 'none', color: alert.ack ? 'var(--text-disabled)' : 'var(--accent-ai)', cursor: 'pointer', fontFamily: 'var(--font-mono)', fontSize: '0.65rem' }}
                            disabled={alert.ack}
                            onClick={(e) => {
                              e.stopPropagation();
                              handleAcknowledgeAlert(alert.id);
                            }}
                          >
                            {alert.ack ? 'ACKNOWLEDGED' : '[ACK]'}
                          </button>
                        </div>
                      </div>
                      <h4 style={{ fontSize: '0.8rem', fontWeight: 600, color: alert.ack ? 'var(--text-secondary)' : 'var(--text-primary)' }}>{alert.title}</h4>
                      <p style={{ fontSize: '0.7rem', color: 'var(--text-secondary)', lineHeight: '1.3' }}>{alert.desc}</p>
                    </div>
                  ))}
                </div>
              </div>

              {/* Context Inspector Panel on Active Warnings view */}
              <div className="hud-widget" style={{ minHeight: '220px', display: 'flex', flexDirection: 'column' }}>
                <div className="hud-widget-title">Selected Inspect Context</div>
                {renderContextInspector()}
              </div>
            </>
          )}

        </aside>

        {/* ====================================================================
           COLLAPSIBLE AI COPILOT ASSISTANT (SLIDES FROM RIGHT EDGE)
           ==================================================================== */}
        <div className={`copilot-panel ${copilotCollapsed ? 'collapsed' : ''}`} style={{ display: 'flex', flexDirection: 'column', overflow: 'hidden' }}>
          <button className="copilot-toggle-btn" onClick={() => setCopilotCollapsed(!copilotCollapsed)}>
            {copilotCollapsed ? <ChevronLeft size={16} /> : <ChevronRight size={16} />}
          </button>
          
          <div className="hud-widget-title" style={{ padding: '1rem', borderBottom: '1px solid var(--border-color)', margin: 0, display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <span>AI SAFETY COPILOT</span>
            <span style={{ fontSize: '0.6rem', color: 'var(--text-secondary)' }}>ACTIVE DECISION ASSISTANT</span>
          </div>

          <div style={{ flex: 1, padding: '1rem', overflowY: 'auto', display: 'flex', flexDirection: 'column', gap: '1rem' }}>
            
            {/* PROACTIVE ALERTS / INSIGHTS */}
            {selectedContext && (selectedContext.id === 'TANK-04' || selectedContext.id === 'RSK-104') && (
              <div style={{ background: 'rgba(239, 68, 68, 0.05)', border: '1px solid var(--accent-danger)', padding: '0.5rem 0.75rem', borderRadius: '2px', animation: 'blink 2s infinite' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', fontWeight: 'bold', fontSize: '0.65rem', color: 'var(--accent-danger)', marginBottom: '0.15rem' }}>
                  <span>🚨 NEW PROACTIVE INSIGHT</span>
                  <span style={{ fontSize: '0.55rem' }}>IMMEDIATE</span>
                </div>
                <p style={{ fontSize: '0.65rem', color: 'var(--text-primary)', lineHeight: '1.3' }}>
                  Critical temperature limit exceeded on TANK-04. Structural runaway threat detected. Bypass valves are armed.
                </p>
              </div>
            )}

            {/* CONFIDENCE GAUGES */}
            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '0.4rem', background: 'rgba(0,0,0,0.12)', padding: '0.5rem', border: '1px solid var(--border-color)', borderRadius: '2px' }}>
              <div>
                <div style={{ fontSize: '0.5rem', color: 'var(--text-disabled)', fontFamily: 'var(--font-mono)' }}>AI CONFIDENCE</div>
                <div style={{ fontSize: '0.8rem', fontWeight: 700, color: 'var(--accent-ai)' }}>{copilotData.gauges.aiConfidence}</div>
              </div>
              <div>
                <div style={{ fontSize: '0.5rem', color: 'var(--text-disabled)', fontFamily: 'var(--font-mono)' }}>PRED ACCURACY</div>
                <div style={{ fontSize: '0.8rem', fontWeight: 700, color: 'var(--accent-ai)' }}>{copilotData.gauges.predictionConfidence}</div>
              </div>
              <div>
                <div style={{ fontSize: '0.5rem', color: 'var(--text-disabled)', fontFamily: 'var(--font-mono)' }}>EVIDENCE STATUS</div>
                <div style={{ fontSize: '0.8rem', fontWeight: 700, color: 'var(--accent-success)' }}>{copilotData.gauges.evidenceCompleteness}</div>
              </div>
              <div>
                <div style={{ fontSize: '0.5rem', color: 'var(--text-disabled)', fontFamily: 'var(--font-mono)' }}>COMPLIANCE COV</div>
                <div style={{ fontSize: '0.8rem', fontWeight: 700, color: 'var(--accent-warning)' }}>{copilotData.gauges.complianceCoverage}</div>
              </div>
            </div>

            {/* REASONING TIMELINE */}
            <div style={{ borderBottom: '1px dashed var(--border-color)', paddingBottom: '0.6rem' }}>
              <div style={{ fontSize: '0.6rem', color: 'var(--text-secondary)', fontFamily: 'var(--font-mono)', marginBottom: '0.35rem' }}>REASONING STAGE</div>
              <div style={{ display: 'flex', gap: '0.15rem', alignItems: 'center', fontSize: '0.55rem', fontFamily: 'var(--font-mono)', overflowX: 'auto', paddingBottom: '0.15rem' }}>
                {[
                  { id: 1, label: 'Telem' },
                  { id: 2, label: 'Pattern' },
                  { id: 3, label: 'Retrieve' },
                  { id: 4, label: 'Compliance' },
                  { id: 5, label: 'Recommend' },
                  { id: 6, label: 'SafetyInt' },
                  { id: 7, label: 'Guidance' }
                ].map((step, idx) => {
                  const active = step.id === copilotData.stage;
                  const done = step.id < copilotData.stage;
                  return (
                    <React.Fragment key={step.id}>
                      <span style={{ 
                        padding: '0.05rem 0.2rem', 
                        border: '1px solid',
                        borderColor: active ? 'var(--accent-ai)' : 'transparent',
                        color: active ? 'var(--accent-ai)' : (done ? 'var(--text-primary)' : 'var(--text-disabled)'),
                        fontWeight: active ? 'bold' : 'normal'
                      }}>
                        {step.label}
                      </span>
                      {idx < 6 && <span style={{ color: 'var(--text-disabled)', fontSize: '0.5rem' }}>&gt;</span>}
                    </React.Fragment>
                  )
                })}
              </div>
            </div>

            {/* 1. CURRENT SITUATION */}
            <div>
              <span className="telemetry-label" style={{ fontSize: '0.6rem', color: 'var(--text-secondary)' }}>1. CURRENT SITUATION</span>
              <p style={{ fontSize: '0.7rem', color: 'var(--text-primary)', marginTop: '0.2rem', lineHeight: '1.4' }}>
                {copilotData.situation}
              </p>
            </div>

            {/* 2. WHY THIS MATTERS */}
            <div>
              <span className="telemetry-label" style={{ fontSize: '0.6rem', color: 'var(--text-secondary)' }}>2. WHY THIS MATTERS</span>
              <p style={{ fontSize: '0.7rem', color: 'var(--accent-warning)', marginTop: '0.2rem', lineHeight: '1.4' }}>
                {copilotData.whyMatters}
              </p>
            </div>

            {/* 3. EVIDENCE */}
            <div>
              <span className="telemetry-label" style={{ fontSize: '0.6rem', color: 'var(--text-secondary)' }}>3. EVIDENCE REGISTER</span>
              <div style={{ display: 'flex', flexDirection: 'column', gap: '0.25rem', marginTop: '0.25rem' }}>
                {copilotData.evidence.map((ev, i) => (
                  <div key={i} style={{ display: 'flex', gap: '0.5rem', fontSize: '0.65rem', alignItems: 'center' }}>
                    <span style={{ color: ev.checked ? 'var(--accent-success)' : 'var(--text-disabled)', fontWeight: 'bold' }}>
                      {ev.checked ? '✓' : '✗'}
                    </span>
                    <span style={{ color: ev.checked ? 'var(--text-primary)' : 'var(--text-disabled)' }}>{ev.label}</span>
                  </div>
                ))}
              </div>
            </div>

            {/* 4. RELEVANT HISTORY */}
            <div>
              <span className="telemetry-label" style={{ fontSize: '0.6rem', color: 'var(--text-secondary)' }}>4. RELEVANT HISTORY</span>
              <div style={{ display: 'flex', flexDirection: 'column', gap: '0.35rem', marginTop: '0.25rem' }}>
                {copilotData.history.map((h, i) => (
                  <div key={i} style={{ border: '1px solid var(--border-color)', background: 'rgba(255,255,255,0.01)', padding: '0.4rem', fontSize: '0.65rem', borderRadius: '2px' }}>
                    <div style={{ display: 'flex', justifyContent: 'space-between', fontWeight: 600 }}>
                      <span>{h.name}</span>
                      <span className="text-ai">{h.similarity} Match</span>
                    </div>
                    <div style={{ fontSize: '0.6rem', color: 'var(--text-secondary)', marginTop: '0.15rem' }}>Lessons: {h.lessons}</div>
                  </div>
                ))}
              </div>
            </div>

            {/* 5. COMPLIANCE STATUS */}
            <div>
              <span className="telemetry-label" style={{ fontSize: '0.6rem', color: 'var(--text-secondary)' }}>5. COMPLIANCE AUDITS</span>
              <div style={{ display: 'flex', flexDirection: 'column', gap: '0.25rem', marginTop: '0.25rem' }}>
                {copilotData.compliance.map((c, i) => (
                  <div key={i} style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.65rem', alignItems: 'center' }}>
                    <span style={{ color: c.status === 'PASS' ? 'var(--text-primary)' : 'var(--text-secondary)' }}>{c.standard}</span>
                    <span className={`badge-status ${c.status === 'PASS' ? 'success' : 'danger'}`} style={{ fontSize: '0.5rem', padding: '0.05rem 0.2rem' }}>
                      {c.status}
                    </span>
                  </div>
                ))}
              </div>
            </div>

            {/* 6. RECOMMENDED ACTIONS */}
            <div>
              <span className="telemetry-label" style={{ fontSize: '0.6rem', color: 'var(--text-secondary)' }}>6. MITIGATION PLAN</span>
              <div style={{ display: 'flex', flexDirection: 'column', gap: '0.35rem', marginTop: '0.25rem' }}>
                {copilotData.actions.map((act, i) => (
                  <div key={i} style={{ border: '1px solid rgba(16, 185, 129, 0.2)', background: 'rgba(16, 185, 129, 0.01)', padding: '0.4rem', fontSize: '0.65rem', borderRadius: '2px' }}>
                    <div style={{ display: 'flex', justifyContent: 'space-between', fontWeight: 600 }}>
                      <span className="text-success">{act.action}</span>
                      <span style={{ fontSize: '0.55rem', padding: '0.05rem 0.25rem', fontFamily: 'var(--font-mono)', border: '1px solid var(--border-color)' }}>{act.priority}</span>
                    </div>
                    <div style={{ fontSize: '0.6rem', color: 'var(--text-secondary)', marginTop: '0.15rem' }}>
                      Eff: {act.effectiveness} | Time: {act.time} | Status: {act.status}
                    </div>
                  </div>
                ))}
              </div>
            </div>

            {/* 7. PREDICTED OUTCOME */}
            <div style={{ borderTop: '1px solid var(--border-color)', paddingTop: '0.6rem', marginTop: '0.4rem' }}>
              <span className="telemetry-label" style={{ fontSize: '0.6rem', color: 'var(--text-secondary)' }}>7. PREDICTED OUTCOME</span>
              <div style={{ display: 'flex', flexDirection: 'column', gap: '0.4rem', fontSize: '0.65rem', marginTop: '0.25rem' }}>
                <div>
                  <strong style={{ color: 'var(--accent-danger)' }}>WITHOUT INTERVENTION:</strong>
                  <p style={{ color: 'var(--text-primary)', marginTop: '0.1rem', lineHeight: '1.3' }}>{copilotData.outcome.without}</p>
                </div>
                {copilotData.outcome.with !== 'N/A' && (
                  <div>
                    <strong style={{ color: 'var(--accent-success)' }}>WITH INTERVENTION:</strong>
                    <p style={{ color: 'var(--text-primary)', marginTop: '0.1rem', lineHeight: '1.3' }}>{copilotData.outcome.with}</p>
                  </div>
                )}
              </div>
            </div>

          </div>
        </div>

      {/* Real-time Enterprise Notification Toast container */}
      <div className="notification-toast-container">
        {notifications.map((toast) => (
          <div key={toast.id} className={`notification-toast toast-${toast.severity}`}>
            <div className="notification-toast-title">
              <span>{toast.title}</span>
              <button 
                style={{ background: 'none', border: 'none', color: 'var(--text-disabled)', cursor: 'pointer', fontSize: '0.65rem' }}
                onClick={() => setNotifications(prev => prev.filter(n => n.id !== toast.id))}
              >
                ✕
              </button>
            </div>
            <div className="notification-toast-msg">{toast.message}</div>
          </div>
        ))}
      </div>

      {/* Command Palette Modal (Ctrl + K) */}
      {commandPaletteOpen && (
        <div className="command-palette-overlay" onClick={() => setCommandPaletteOpen(false)}>
          <div className="command-palette-modal" onClick={(e) => e.stopPropagation()}>
            <div style={{ display: 'flex', alignItems: 'center', paddingRight: '0.75rem' }}>
              <input 
                type="text" 
                autoFocus 
                className="command-palette-input" 
                placeholder="Type to search assets, workers, zones, risks, modules..." 
                value={commandSearchQuery}
                onChange={(e) => setCommandSearchQuery(e.target.value)}
              />
              <span style={{ fontSize: '0.55rem', color: 'var(--text-disabled)', fontFamily: 'var(--font-mono)' }}>ESC</span>
            </div>

            <div className="command-palette-results">
              {[
                { type: 'MODULE', label: 'Executive Command Center', tab: 'overview' },
                { type: 'MODULE', label: '3D Digital Twin Workspace', tab: 'twin' },
                { type: 'MODULE', label: 'Sensor Network Telemetry', tab: 'sensors' },
                { type: 'MODULE', label: 'Safety Intelligence Workspace', tab: 'predictions' },
                { type: 'MODULE', label: 'Incident Investigation Workspace', tab: 'investigate' },
                { type: 'MODULE', label: 'Response Orchestration Center', tab: 'response' },
                { type: 'MODULE', label: 'Recovery Management Center', tab: 'recovery' },
                { type: 'MODULE', label: 'Asset Health & Predictive Maintenance', tab: 'assets' },
                { type: 'MODULE', label: 'Reports & Analytics Center', tab: 'reports' },
                { type: 'MODULE', label: 'Administration & System Configuration', tab: 'admin' },
                { type: 'EQUIPMENT', label: 'TANK-04 Thermal Reactor Vessel', context: { type: 'machine', id: 'TANK-04' } },
                { type: 'EQUIPMENT', label: 'PUMP-06 Rig-12 Hydraulic Pump', context: { type: 'machine', id: 'PUMP-06' } },
                { type: 'RISK', label: 'RSK-104 Thermal Runaway Risk in Zone C', context: { type: 'risk', id: 'RSK-104' } },
                { type: 'WORKER', label: 'R. Madhu (Safety Lead)', context: { type: 'worker', id: 'W-101' } },
                { type: 'WORKER', label: 'K. Kaushik (Operator)', context: { type: 'worker', id: 'W-102' } }
              ]
              .filter(item => !commandSearchQuery || item.label.toLowerCase().includes(commandSearchQuery.toLowerCase()))
              .map((item, idx) => (
                <div 
                  key={idx} 
                  className="command-palette-item"
                  onClick={() => {
                    if (item.tab) setActiveTab(item.tab)
                    if (item.context) {
                      setSelectedContext(item.context)
                      if (item.context.type === 'machine') setActiveTab('assets')
                      if (item.context.type === 'risk') setActiveTab('predictions')
                    }
                    setCommandPaletteOpen(false)
                  }}
                >
                  <div style={{ display: 'flex', gap: '0.5rem', alignItems: 'center' }}>
                    <span style={{ fontSize: '0.5rem', padding: '0.05rem 0.25rem', border: '1px solid var(--border-color)', color: 'var(--accent-ai)', fontFamily: 'var(--font-mono)' }}>{item.type}</span>
                    <span>{item.label}</span>
                  </div>
                  <span style={{ fontSize: '0.55rem', color: 'var(--text-disabled)' }}>Jump to →</span>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}

      </div>
    </div>
  )
}
