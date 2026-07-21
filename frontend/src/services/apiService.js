const BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

class ApiService {
  constructor() {
    this.baseUrl = BASE_URL;
    this.token = null;
  }

  setToken(token) {
    this.token = token;
  }

  async request(path, options = {}) {
    const url = `${this.baseUrl}${path}`;
    const headers = {
      'Content-Type': 'application/json',
      ...(this.token ? { 'Authorization': `Bearer ${this.token}` } : {}),
      ...(options.headers || {})
    };

    try {
      const response = await fetch(url, {
        ...options,
        headers
      });

      if (!response.ok) {
        const errorText = await response.text();
        let errorBody;
        try {
          errorBody = JSON.parse(errorText);
        } catch {
          errorBody = { message: errorText };
        }
        throw new Error(errorBody.detail || errorBody.message || `HTTP error! Status: ${response.status}`);
      }

      return await response.json();
    } catch (error) {
      console.warn(`API request to ${path} failed:`, error.message);
      throw error;
    }
  }

  // Health probe
  async getHealth() {
    return this.request('/health');
  }

  // Dashboard Aggregation
  async getExecutiveSummary() {
    return this.request('/api/v1/dashboard/executive-summary');
  }

  // Digital Twin Projections
  async getDigitalTwinRoot() {
    return this.request('/api/v1/digital-twin');
  }

  async getDigitalTwinPlant() {
    return this.request('/api/v1/digital-twin/plant');
  }

  async getDigitalTwinZones() {
    return this.request('/api/v1/digital-twin/zones');
  }

  async getDigitalTwinZone(zoneId) {
    return this.request(`/api/v1/digital-twin/zones/${zoneId}`);
  }

  async getDigitalTwinMachine(machineId) {
    return this.request(`/api/v1/digital-twin/machines/${machineId}`);
  }

  async getDigitalTwinSensor(sensorId) {
    return this.request(`/api/v1/digital-twin/sensors/${sensorId}`);
  }

  // Risks Engine
  async getActiveRisks() {
    return this.request('/api/v1/risks/active');
  }

  async getRisks() {
    return this.request('/api/v1/risks/');
  }

  async getRiskHistory() {
    return this.request('/api/v1/risks/history');
  }

  async getRiskStatisticsSummary() {
    return this.request('/api/v1/risks/statistics/summary');
  }

  // Event Ingestion
  async getEvents(params = {}) {
    const query = new URLSearchParams(params).toString();
    return this.request(`/api/v1/events?${query}`);
  }

  // Spatial & Heatmaps
  async getPlantMap() {
    return this.request('/api/v1/spatial/map');
  }

  async getHeatmaps(layers = ['temp']) {
    const query = layers.map(l => `layers=${encodeURIComponent(l)}`).join('&');
    return this.request(`/api/v1/spatial/heatmaps?${query}`);
  }

  async getDangerousZones() {
    return this.request('/api/v1/analytics/zones/dangerous');
  }

  async getSafetyIntelligenceCard(riskId) {
    return this.request(`/api/v1/knowledge/cards/${riskId}`);
  }

  async getInvestigationWorkspace(riskId) {
    return this.request(`/api/v1/intelligence/investigation/${riskId}`);
  }

  // Response Orchestration Engine (Phase 5)
  async startResponse(incidentId, payload = {}) {
    return this.request('/api/v1/response/start', {
      method: 'POST',
      body: JSON.stringify({ incident_id: incidentId, ...payload })
    });
  }

  async executeResponseStep(incidentId, stepIndex, payload = {}) {
    return this.request('/api/v1/response/execute-step', {
      method: 'POST',
      body: JSON.stringify({ incident_id: incidentId, step_index: stepIndex, ...payload })
    });
  }

  async pauseResponse(incidentId) {
    return this.request('/api/v1/response/pause', {
      method: 'POST',
      body: JSON.stringify({ incident_id: incidentId })
    });
  }

  async cancelResponse(incidentId) {
    return this.request('/api/v1/response/cancel', {
      method: 'POST',
      body: JSON.stringify({ incident_id: incidentId })
    });
  }

  async getResponseIncident(incidentId) {
    return this.request(`/api/v1/response/${incidentId}`);
  }

  async getResponseHistory() {
    return this.request('/api/v1/response/history');
  }

  // Recovery Management Engine (Phase 5)
  async getRecoveryIncident(incidentId) {
    return this.request(`/api/v1/recovery/${incidentId}`);
  }

  async startRecovery(incidentId, payload = {}) {
    return this.request('/api/v1/recovery/start', {
      method: 'POST',
      body: JSON.stringify({ incident_id: incidentId, ...payload })
    });
  }

  async updateRecovery(incidentId, payload = {}) {
    return this.request('/api/v1/recovery/update', {
      method: 'POST',
      body: JSON.stringify({ incident_id: incidentId, ...payload })
    });
  }

  async approveRecovery(incidentId, role, payload = {}) {
    return this.request('/api/v1/recovery/approve', {
      method: 'POST',
      body: JSON.stringify({ incident_id: incidentId, role: role, ...payload })
    });
  }

  async completeRecovery(incidentId) {
    return this.request('/api/v1/recovery/complete', {
      method: 'POST',
      body: JSON.stringify({ incident_id: incidentId })
    });
  }

  async getRecoveryHistory() {
    return this.request('/api/v1/recovery/history');
  }

  // Asset Health Predictive Maintenance Engine (Phase 5)
  async getAssets() {
    return this.request('/api/v1/assets');
  }

  async getAsset(assetId) {
    return this.request(`/api/v1/assets/${assetId}`);
  }

  async getAssetsHealth() {
    return this.request('/api/v1/assets/health');
  }

  async getAssetsPredictions() {
    return this.request('/api/v1/assets/predictions');
  }

  async getAssetsMaintenance() {
    return this.request('/api/v1/assets/maintenance');
  }

  async createAssetWorkOrder(payload = {}) {
    return this.request('/api/v1/assets/workorders/create', {
      method: 'POST',
      body: JSON.stringify(payload)
    });
  }

  async updateAssetWorkOrder(payload = {}) {
    return this.request('/api/v1/assets/workorders/update', {
      method: 'POST',
      body: JSON.stringify(payload)
    });
  }

  async getAssetHistory(assetId) {
    return this.request(`/api/v1/assets/history/${assetId}`);
  }

  // Enterprise Authentication (Phase 5)
  async login(username, password) {
    return this.request('/api/login', {
      method: 'POST',
      body: JSON.stringify({ username, password })
    });
  }

  async logout() {
    return this.request('/api/logout', {
      method: 'POST'
    });
  }

  async getMe() {
    return this.request('/api/me');
  }

  // Enterprise Administration & Configuration (Phase 5)
  async getAdminUsers() {
    return this.request('/api/v1/admin/users');
  }

  async getAdminConfig() {
    return this.request('/api/v1/admin/config');
  }

  async getAdminModels() {
    return this.request('/api/v1/admin/models');
  }

  async getAdminServices() {
    return this.request('/api/v1/admin/services');
  }

  async getAdminAudits() {
    return this.request('/api/v1/admin/audits');
  }

  async updateAdminConfig(payload = {}) {
    return this.request('/api/v1/admin/config/update', {
      method: 'POST',
      body: JSON.stringify(payload)
    });
  }

  async deployAdminModel(payload = {}) {
    return this.request('/api/v1/admin/model/deploy', {
      method: 'POST',
      body: JSON.stringify(payload)
    });
  }
}

export const apiService = new ApiService();

