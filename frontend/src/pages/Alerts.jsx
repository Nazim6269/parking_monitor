import React, { useState, useEffect, useCallback } from 'react';
import { fetchAlerts, acknowledgeAlert } from '../api/client';

function Alerts() {
  const [alerts, setAlerts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [severity, setSeverity] = useState('');
  const [acknowledged, setAcknowledged] = useState('');
  const [lastUpdate, setLastUpdate] = useState(null);

  const loadData = useCallback(() => {
    const filters = {};
    if (severity) filters.severity = severity;
    if (acknowledged) filters.is_acknowledged = acknowledged;

    fetchAlerts(filters)
      .then(res => {
        setAlerts(res.results || res);
        setLoading(false);
        setLastUpdate(new Date().toLocaleTimeString());
      })
      .catch(console.error);
  }, [severity, acknowledged]);

  useEffect(() => {
    loadData();
    const interval = setInterval(loadData, 10000);
    return () => clearInterval(interval);
  }, [loadData]);

  const handleAcknowledge = async (id) => {
    try {
      await acknowledgeAlert(id);
      loadData();
    } catch (err) {
      console.error('Failed to acknowledge alert:', err);
    }
  };

  const getSeverityBadge = (sev) => {
    switch (sev) {
      case 'CRITICAL': return 'badge-critical';
      case 'WARNING': return 'badge-warning';
      case 'INFO': return 'badge-info';
      default: return '';
    }
  };

  if (loading) return <div className="loading">Loading alerts...</div>;

  return (
    <div>
      <div className="section-header">
        <h1 className="page-title">Alert Management</h1>
        <span className="refresh-indicator">Last updated: {lastUpdate} (auto-refresh 10s)</span>
      </div>

      <div className="filters-bar">
        <select value={severity} onChange={e => setSeverity(e.target.value)}>
          <option value="">All Severities</option>
          <option value="CRITICAL">Critical</option>
          <option value="WARNING">Warning</option>
          <option value="INFO">Info</option>
        </select>
        <select value={acknowledged} onChange={e => setAcknowledged(e.target.value)}>
          <option value="">All Status</option>
          <option value="false">Unacknowledged</option>
          <option value="true">Acknowledged</option>
        </select>
      </div>

      <div className="data-table-container">
        <table className="data-table">
          <thead>
            <tr>
              <th>Severity</th>
              <th>Type</th>
              <th>Device</th>
              <th>Zone</th>
              <th>Message</th>
              <th>Created</th>
              <th>Status</th>
              <th>Action</th>
            </tr>
          </thead>
          <tbody>
            {alerts.length === 0 ? (
              <tr><td colSpan="8" style={{ textAlign: 'center', color: '#888' }}>No alerts found</td></tr>
            ) : alerts.map(a => (
              <tr key={a.id}>
                <td><span className={`badge ${getSeverityBadge(a.severity)}`}>{a.severity}</span></td>
                <td>{a.alert_type.replace('_', ' ')}</td>
                <td>{a.device_code}</td>
                <td>{a.zone_name}</td>
                <td style={{ maxWidth: '300px', overflow: 'hidden', textOverflow: 'ellipsis' }}>{a.message}</td>
                <td>{new Date(a.created_at).toLocaleString()}</td>
                <td>{a.is_acknowledged ? 'Acknowledged' : 'Active'}</td>
                <td>
                  {!a.is_acknowledged && (
                    <button className="btn btn-sm btn-primary" onClick={() => handleAcknowledge(a.id)}>
                      Acknowledge
                    </button>
                  )}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}

export default Alerts;
