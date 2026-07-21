import { create } from 'zustand';

export const useStore = create((set) => ({
  progress: 0,
  setProgress: (p) => set({ progress: p }),
  activeScene: 0,
  setActiveScene: (s) => set({ activeScene: s }),
  isLoaded: false,
  setLoaded: (l) => set({ isLoaded: l }),
  view: 'briefing', // 'briefing' | 'dashboard'
  setView: (v) => set({ view: v }),
  
  // Dashboard views navigation
  activeTab: 'overview', // 'overview' | 'twin' | 'sensors' | 'predictions' | 'timeline' | 'heatmap'
  setActiveTab: (t) => set({ activeTab: t }),
  
  // Digital Twin click Raycasting
  selectedEquipment: null, // { name, status, temp, pressure, vibration, risk, lastInspection }
  setSelectedEquipment: (e) => set({ selectedEquipment: e }),

  // Centralized Unified Selection Model (ARGUS Phase 8)
  // Supported selectable entities: 'plant' | 'zone' | 'machine' | 'sensor' | 'worker' | 'permit' | 'maintenance' | 'risk'
  selectedContext: {
    type: 'risk',
    id: 'RSK-104',
    data: {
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
    }
  },
  setSelectedContext: (ctx) => set({ selectedContext: ctx }),

  // Auth & Roles Management (Phase 5)
  isAuthenticated: false,
  user: null,
  loginUser: (username, role) => set({ isAuthenticated: true, user: { username, role } }),
  logoutUser: () => set({ isAuthenticated: false, user: null }),
}));

