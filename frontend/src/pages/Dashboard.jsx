import React, { useState, useEffect, useCallback } from 'react';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';
import { fetchDashboard, fetchHourlyUsage, fetchZones } from '../api/client';

function Dashboard() {
  const [data, setData] = useState(null);
  const [hourly, setHourly] = useState([]);
  const [zones, setZones] = useState([]);
  const [selectedZone, setSelectedZone] = useState('');
  const [date, setDate] = useState(new Date().toISOString().split('T')[0]);
  const [lastUpdate, setLastUpdate] = useState(null);

  const loadData = useCallback(() => {
    fetchDashboard(date).then(setData).catch(console.error);
    fetchHourlyUsage(date, selectedZone || undefined).then(setHourly).catch(console.error);
    setLastUpdate(new Date().toLocaleTimeString());
  }, [date, selectedZone]);

  useEffect(() => {
    fetchZones().then(setZones).catch(console.error);
  }, []);

  useEffect(() => {
    loadData();
    const interval = setInterval(loadData, 10000);
    return () => clearInterval(interval);
  }, [loadData]);

  if (!data) return <div className="loading">Loading dashboard...</div>;

  return (
    <div>
      <div className="section-header">
        <h1 className="page-title">Dashboard</h1>
        <span className="refresh-indicator">Last updated: {lastUpdate} (auto-refresh 10s)</span>
      </div>

      <div className="filters-bar">
        <input type="date" value={date} onChange={e => setDate(e.target.value)} />
      </div>

      <div className="summary-cards">
        <div className="summary-card info">
          <div className="label">Total Events</div>
          <div className="value">{data.total_parking_events}</div>
        </div>
        <div className="summary-card success">
          <div className="label">Current Occupancy</div>
          <div className="value">{data.current_occupancy_count}</div>
        </div>
        <div className="summary-card info">
          <div className="label">Active Devices</div>
          <div className="value">{data.active_devices}</div>
        </div>
        <div className="summary-card danger">
          <div className="label">Alerts Today</div>
          <div className="value">{data.alerts_triggered}</div>
        </div>
        <div className="summary-card warning">
          <div className="label">Efficiency</div>
          <div className="value">{data.efficiency.percentage}%</div>
        </div>
      </div>

      <div className="section-header">
        <h3>Zone Overview</h3>
      </div>
      <div className="data-table-container">
        <table className="data-table">
          <thead>
            <tr>
              <th>Zone</th>
              <th>Total Slots</th>
              <th>Occupied</th>
              <th>Occupancy Rate</th>
              <th>Target</th>
              <th>Actual</th>
              <th>Efficiency</th>
            </tr>
          </thead>
          <tbody>
            {data.zones.map(z => (
              <tr key={z.zone_id}>
                <td>{z.zone}</td>
                <td>{z.total_slots}</td>
                <td>{z.occupied}</td>
                <td>{z.occupancy_rate}%</td>
                <td>{z.target}</td>
                <td>{z.actual}</td>
                <td>
                  <span className={`badge ${z.efficiency_pct >= 80 ? 'badge-ok' : z.efficiency_pct >= 50 ? 'badge-warning' : 'badge-critical'}`}>
                    {z.efficiency_pct}%
                  </span>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <div className="chart-container">
        <div className="section-header">
          <h3>Hourly Usage</h3>
          <select value={selectedZone} onChange={e => setSelectedZone(e.target.value)}>
            <option value="">All Zones</option>
            {zones.map(z => (
              <option key={z.id} value={z.id}>{z.name}</option>
            ))}
          </select>
        </div>
        <ResponsiveContainer width="100%" height={300}>
          <BarChart data={hourly}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="hour" tickFormatter={h => `${h}:00`} />
            <YAxis />
            <Tooltip labelFormatter={h => `${h}:00`} />
            <Bar dataKey="count" fill="#4fc3f7" radius={[4, 4, 0, 0]} />
          </BarChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}

export default Dashboard;
