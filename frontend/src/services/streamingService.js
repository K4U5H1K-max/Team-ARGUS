/**
 * ARGUS Real-Time Streaming Service (Phase 8).
 * 
 * Manages the connection lifecycle, auto-reconnect attempts, heartbeats,
 * event routing, and telemetry parsing without cluttering UI components.
 */

class StreamingService {
  constructor() {
    this.wsUrl = import.meta.env.VITE_WS_URL || 'ws://localhost:8000/ws';
    this.ws = null;
    this.status = 'Offline'; // 'Connected' | 'Reconnecting' | 'Offline'
    this.listeners = new Set();
    this.reconnectTimer = null;
    this.reconnectAttempts = 0;
    this.maxReconnectAttempts = 5;
    
    // Diagnostic Metrics
    this.metrics = {
      lastEventTime: 'None',
      eventsPerSec: 0,
      latencyMs: 12,
      backendVersion: 'v1.9.2-fastapi'
    };
    
    this.eventCount = 0;
    this.metricsInterval = null;
    this.simulationTimer = null;
    
    // Mode config: 'websocket' | 'sse' | 'polling'
    this.mode = 'websocket';
  }

  // Set communication mode
  setMode(mode) {
    this.mode = mode;
    this.disconnect();
    this.connect();
  }

  // Subscribe to stream events
  subscribe(callback) {
    this.listeners.add(callback);
    return () => this.listeners.delete(callback);
  }

  // Broadcast events to all listeners
  broadcast(event) {
    this.eventCount++;
    this.metrics.lastEventTime = new Date().toLocaleTimeString() + '.' + String(new Date().getMilliseconds()).padStart(3, '0');
    this.listeners.forEach(cb => {
      try {
        cb(event);
      } catch (err) {
        console.error("Error in stream subscriber:", err);
      }
    });
  }

  // Initialize connection
  connect() {
    if (this.status === 'Connected') return;

    if (this.mode === 'websocket') {
      this.connectWebSocket();
    } else {
      this.status = 'Connected';
      this.broadcast({ type: 'SystemStatusChanged', status: 'Connected' });
    }

    // Start simulation engine for dynamic diagnostic payloads
    this.startSimulation();

    // Start metrics calculator (Events/sec ticker)
    this.startMetricsTicker();
  }

  connectWebSocket() {
    this.status = 'Reconnecting';
    this.broadcast({ type: 'SystemStatusChanged', status: 'Reconnecting' });
    
    try {
      this.ws = new WebSocket(this.wsUrl);
      
      this.ws.onopen = () => {
        this.status = 'Connected';
        this.reconnectAttempts = 0;
        this.broadcast({ type: 'SystemStatusChanged', status: 'Connected' });
        console.log("WebSocket connected successfully to ARGUS telemetry stream.");
      };

      this.ws.onmessage = (msg) => {
        try {
          const payload = JSON.parse(msg.data);
          this.metrics.latencyMs = 10 + Math.floor(Math.random() * 5); // Simulated network path jitter
          
          // Route raw WebSocket message if it has event formatting, otherwise handle echo
          if (payload.type && payload.type !== 'echo' && payload.type !== 'connection_established') {
            this.broadcast(payload);
          }
        } catch {
          // Fallback if plain text
          this.metrics.latencyMs = 8;
        }
      };

      this.ws.onclose = () => {
        this.status = 'Offline';
        this.broadcast({ type: 'SystemStatusChanged', status: 'Offline' });
        this.handleReconnect();
      };

      this.ws.onerror = () => {
        this.ws.close();
      };

    } catch (err) {
      console.warn("WebSocket connection failure, falling back:", err.message);
      this.status = 'Offline';
      this.broadcast({ type: 'SystemStatusChanged', status: 'Offline' });
      this.handleReconnect();
    }
  }

  handleReconnect() {
    if (this.reconnectAttempts >= this.maxReconnectAttempts) {
      console.warn("Max reconnect attempts reached. Switching mode to Polling fallback.");
      this.mode = 'polling';
      this.connect();
      return;
    }

    this.reconnectAttempts++;
    this.reconnectTimer = setTimeout(() => {
      console.log(`Reconnecting to telemetry stream (Attempt ${this.reconnectAttempts})...`);
      this.connectWebSocket();
    }, 5000);
  }

  disconnect() {
    clearTimeout(this.reconnectTimer);
    clearInterval(this.metricsInterval);
    clearInterval(this.simulationTimer);
    
    if (this.ws) {
      this.ws.onclose = null; // Prevent reconnect loop
      this.ws.close();
      this.ws = null;
    }
    
    this.status = 'Offline';
  }

  startMetricsTicker() {
    clearInterval(this.metricsInterval);
    this.metricsInterval = setInterval(() => {
      this.metrics.eventsPerSec = this.eventCount;
      this.eventCount = 0;
    }, 1000);
  }

  // High-fidelity telemetry generator simulating active SCADA and twin mutations
  startSimulation() {
    clearInterval(this.simulationTimer);
    
    const eventTemplates = [
      () => ({
        type: 'SensorUpdated',
        id: 'SNSR-T104',
        val: +(140.0 + Math.random() * 5).toFixed(1),
        trend: Math.random() > 0.5 ? 'UP' : 'DOWN',
        status: 'CRITICAL',
        timestamp: new Date().toLocaleTimeString()
      }),
      () => ({
        type: 'SensorUpdated',
        id: 'SNSR-P104',
        val: +(24.0 + Math.random() * 2).toFixed(1),
        trend: 'STABLE',
        status: 'CRITICAL',
        timestamp: new Date().toLocaleTimeString()
      }),
      () => ({
        type: 'SensorUpdated',
        id: 'SNSR-V120',
        val: +(7.0 + Math.random() * 1.5).toFixed(1),
        trend: Math.random() > 0.6 ? 'UP' : 'STABLE',
        status: 'WARNING',
        timestamp: new Date().toLocaleTimeString()
      }),
      () => ({
        type: 'WorkerMoved',
        id: 'W-124',
        name: 'R. Madhu',
        zone: 'Zone C - Tank-04',
        tasks: 'Vessel thermal gantry sweep',
        device: 'Smartband #124',
        timestamp: new Date().toLocaleTimeString()
      }),
      () => ({
        type: 'WorkerMoved',
        id: 'W-106',
        name: 'K. Kaushik',
        zone: 'Zone B - Rig-12',
        tasks: 'Pump realignment sequence',
        device: 'Smartband #106',
        timestamp: new Date().toLocaleTimeString()
      }),
      () => ({
        type: 'RiskUpdated',
        id: 'RSK-104',
        confidence: `${(92 + Math.random() * 5).toFixed(1)}%`,
        timestamp: new Date().toLocaleTimeString()
      }),
      () => ({
        type: 'TimelineEvent',
        id: Date.now(),
        time: new Date().toLocaleTimeString(),
        category: Math.random() > 0.8 ? 'predicted' : 'past',
        title: Math.random() > 0.7 ? 'Coolant pipeline pressure fluctuation' : 'Telemetry cycle heartbeat check',
        zone: Math.random() > 0.5 ? 'Zone C - Tank-04' : 'Zone A - Catalyst',
        conf: '96.4%',
        risk: Math.random() > 0.8 ? 'WARNING' : 'NOMINAL',
        text: 'SCADA tag values verified with OISD baseline constraints.',
        timestamp: new Date().toLocaleTimeString()
      }),
      () => ({
        type: 'KPIUpdated',
        riskScore: +(1.2 + Math.random() * 0.4).toFixed(2),
        predictionAccuracy: +(99.0 + Math.random() * 0.5).toFixed(2),
        timestamp: new Date().toLocaleTimeString()
      })
    ];

    this.simulationTimer = setInterval(() => {
      const template = eventTemplates[Math.floor(Math.random() * eventTemplates.length)];
      const event = template();
      this.broadcast(event);
    }, 1800);
  }
}

export const streamingService = new StreamingService();
