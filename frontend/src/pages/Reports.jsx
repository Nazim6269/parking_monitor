import React, { useState, useEffect, useCallback } from 'react';
import { fetchParkingLogs, fetchZones, fetchFacilities } from '../api/client';
import { saveAs } from 'file-saver';
import * as XLSX from 'xlsx';
import jsPDF from 'jspdf';
import autoTable from 'jspdf-autotable';

function Reports() {
  const [logs, setLogs] = useState([]);
  const [zones, setZones] = useState([]);
  const [facilities, setFacilities] = useState([]);
  const [loading, setLoading] = useState(true);
  const [filters, setFilters] = useState({
    facility_id: '',
    zone_id: '',
    date_from: '',
    date_to: '',
    search: '',
  });
  const [sortField, setSortField] = useState('timestamp');
  const [sortDir, setSortDir] = useState('desc');

  useEffect(() => {
    fetchZones().then(setZones).catch(console.error);
    fetchFacilities().then(setFacilities).catch(console.error);
  }, []);

  const loadData = useCallback(() => {
    const params = {};
    Object.entries(filters).forEach(([k, v]) => { if (v) params[k] = v; });
    fetchParkingLogs(params)
      .then(res => {
        setLogs(res.results || res);
        setLoading(false);
      })
      .catch(console.error);
  }, [filters]);

  useEffect(() => {
    loadData();
  }, [loadData]);

  const handleFilterChange = (key, value) => {
    setFilters(prev => ({ ...prev, [key]: value }));
  };

  const sortedLogs = [...logs].sort((a, b) => {
    let aVal = a[sortField];
    let bVal = b[sortField];
    if (sortField === 'timestamp') {
      aVal = new Date(aVal);
      bVal = new Date(bVal);
    }
    if (aVal < bVal) return sortDir === 'asc' ? -1 : 1;
    if (aVal > bVal) return sortDir === 'asc' ? 1 : -1;
    return 0;
  });

  const handleSort = (field) => {
    if (sortField === field) {
      setSortDir(prev => prev === 'asc' ? 'desc' : 'asc');
    } else {
      setSortField(field);
      setSortDir('asc');
    }
  };

  const getExportData = () => sortedLogs.map(l => ({
    'Device': l.device_code,
    'Zone': l.zone_name,
    'Facility': l.facility_name,
    'Occupied': l.is_occupied ? 'Yes' : 'No',
    'Timestamp': new Date(l.timestamp).toLocaleString(),
  }));

  const exportCSV = () => {
    const rows = getExportData();
    if (!rows.length) return;
    const headers = Object.keys(rows[0]);
    const csv = [headers.join(','), ...rows.map(r => headers.map(h => `"${r[h]}"`).join(','))].join('\n');
    const blob = new Blob([csv], { type: 'text/csv;charset=utf-8' });
    saveAs(blob, 'parking_report.csv');
  };

  const exportExcel = () => {
    const rows = getExportData();
    const ws = XLSX.utils.json_to_sheet(rows);
    const wb = XLSX.utils.book_new();
    XLSX.utils.book_append_sheet(wb, ws, 'Report');
    const buf = XLSX.write(wb, { bookType: 'xlsx', type: 'array' });
    saveAs(new Blob([buf]), 'parking_report.xlsx');
  };

  const exportPDF = () => {
    const rows = getExportData();
    if (!rows.length) return;
    const doc = new jsPDF();
    doc.setFontSize(16);
    doc.text('Parking Report', 14, 15);
    const headers = Object.keys(rows[0]);
    autoTable(doc, {
      head: [headers],
      body: rows.map(r => headers.map(h => r[h])),
      startY: 22,
      styles: { fontSize: 8 },
    });
    doc.save('parking_report.pdf');
  };

  const sortIndicator = (field) => {
    if (sortField !== field) return '';
    return sortDir === 'asc' ? ' ^' : ' v';
  };

  if (loading) return <div className="loading">Loading reports...</div>;

  return (
    <div>
      <div className="section-header">
        <h1 className="page-title">Reports</h1>
        <div className="download-buttons">
          <button className="btn btn-success btn-sm" onClick={exportCSV}>CSV</button>
          <button className="btn btn-primary btn-sm" onClick={exportExcel}>Excel</button>
          <button className="btn btn-danger btn-sm" onClick={exportPDF}>PDF</button>
        </div>
      </div>

      <div className="filters-bar">
        <select value={filters.facility_id} onChange={e => handleFilterChange('facility_id', e.target.value)}>
          <option value="">All Facilities</option>
          {facilities.map(f => <option key={f.id} value={f.id}>{f.name}</option>)}
        </select>
        <select value={filters.zone_id} onChange={e => handleFilterChange('zone_id', e.target.value)}>
          <option value="">All Zones</option>
          {zones.map(z => <option key={z.id} value={z.id}>{z.name}</option>)}
        </select>
        <input
          type="date"
          value={filters.date_from}
          onChange={e => handleFilterChange('date_from', e.target.value)}
          placeholder="From"
        />
        <input
          type="date"
          value={filters.date_to}
          onChange={e => handleFilterChange('date_to', e.target.value)}
          placeholder="To"
        />
        <input
          type="text"
          value={filters.search}
          onChange={e => handleFilterChange('search', e.target.value)}
          placeholder="Search device..."
        />
      </div>

      <div className="data-table-container">
        <table className="data-table">
          <thead>
            <tr>
              <th style={{ cursor: 'pointer' }} onClick={() => handleSort('device_code')}>
                Device{sortIndicator('device_code')}
              </th>
              <th style={{ cursor: 'pointer' }} onClick={() => handleSort('zone_name')}>
                Zone{sortIndicator('zone_name')}
              </th>
              <th>Facility</th>
              <th style={{ cursor: 'pointer' }} onClick={() => handleSort('is_occupied')}>
                Status{sortIndicator('is_occupied')}
              </th>
              <th style={{ cursor: 'pointer' }} onClick={() => handleSort('timestamp')}>
                Timestamp{sortIndicator('timestamp')}
              </th>
            </tr>
          </thead>
          <tbody>
            {sortedLogs.length === 0 ? (
              <tr><td colSpan="5" style={{ textAlign: 'center', color: '#888' }}>No records found</td></tr>
            ) : sortedLogs.map(l => (
              <tr key={l.id}>
                <td>{l.device_code}</td>
                <td>{l.zone_name}</td>
                <td>{l.facility_name}</td>
                <td>
                  <span className={`badge ${l.is_occupied ? 'badge-critical' : 'badge-ok'}`}>
                    {l.is_occupied ? 'Occupied' : 'Vacant'}
                  </span>
                </td>
                <td>{new Date(l.timestamp).toLocaleString()}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}

export default Reports;
