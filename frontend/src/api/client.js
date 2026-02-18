import axios from 'axios';

const api = axios.create({
  baseURL: '/api',
});

export function fetchDashboard(date) {
  const params = date ? { date } : {};
  return api.get('/dashboard/summary/', { params }).then(r => r.data);
}

export function fetchDevices() {
  return api.get('/devices/').then(r => r.data);
}

export function fetchAlerts(filters = {}) {
  return api.get('/alerts/', { params: filters }).then(r => r.data);
}

export function acknowledgeAlert(id) {
  return api.patch(`/alerts/${id}/acknowledge/`).then(r => r.data);
}

export function fetchHourlyUsage(date, zoneId) {
  const params = { date };
  if (zoneId) params.zone_id = zoneId;
  return api.get('/analytics/hourly/', { params }).then(r => r.data);
}

export function fetchParkingLogs(filters = {}) {
  return api.get('/parking-logs/', { params: filters }).then(r => r.data);
}

export function fetchZones() {
  return api.get('/dashboard/zones/').then(r => r.data);
}

export function fetchFacilities() {
  return api.get('/dashboard/facilities/').then(r => r.data);
}

export default api;
