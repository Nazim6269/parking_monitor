import React, { useState, useEffect, useCallback } from 'react';
import { fetchDevices } from '../api/client';

function getStatus(device) {
  if (device.health_score < 30) return 'critical';
  if (device.health_score < 70) return 'warning';
  return 'ok';
}

function getHealthColor(score) {
  if (score >= 70) return 'health-good';
  if (score >= 30) return 'health-warning';
  return 'health-critical';
}

function formatTime(ts) {
  if (!ts) return 'Never';
  return new Date(ts).toLocaleString();
}

function Monitoring() {
  const [devices, setDevices] = useState([]);
  const [loading, setLoading] = useState(true);
  const [lastUpdate, setLastUpdate] = useState(null);

  const loadData = useCallback(() => {
    fetchDevices()
      .then(res => {
        setDevices(res.results || res);
        setLoading(false);
        setLastUpdate(new Date().toLocaleTimeString());
      })
      .catch(console.error);
  }, []);

  useEffect(() => {
    loadData();
    const interval = setInterval(loadData, 10000);
    return () => clearInterval(interval);
  }, [loadData]);

  if (loading) return <div className="loading">Loading devices...</div>;

  return (
    <div>
      <div className="section-header">
        <h1 className="page-title">Live Monitoring</h1>
        <span className="refresh-indicator">Last updated: {lastUpdate} (auto-refresh 10s)</span>
      </div>

      <div className="data-table-container">
        <table className="data-table">
          <thead>
            <tr>
              <th>Device Code</th>
              <th>Zone</th>
              <th>Slot</th>
              <th>Last Seen</th>
              <th>Status</th>
              <th>Health Score</th>
            </tr>
          </thead>
          <tbody>
            {devices.map(d => {
              const status = getStatus(d);
              return (
                <tr key={d.id}>
                  <td><strong>{d.device_code}</strong></td>
                  <td>{d.zone_name}</td>
                  <td>{d.slot_number}</td>
                  <td>{formatTime(d.last_seen)}</td>
                  <td>
                    <span className={`badge badge-${status}`}>
                      {status.toUpperCase()}
                    </span>
                  </td>
                  <td>
                    <div className="health-bar">
                      <div
                        className={`health-bar-fill ${getHealthColor(d.health_score)}`}
                        style={{ width: `${d.health_score}%` }}
                      />
                    </div>
                    {d.health_score}
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
    </div>
  );
}

export default Monitoring;
