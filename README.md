# Smart Car Parking Monitoring & Alert System

A full-stack web application for monitoring a multi-zone parking facility. IoT devices attached to parking slots send telemetry data periodically. The system ingests that data, applies business logic, detects anomalies, generates alerts, and displays everything in a real-time monitoring dashboard.

## Technology Stack

| Layer    | Technology                                    |
|----------|-----------------------------------------------|
| Backend  | Python 3.12, Django 6.0, Django REST Framework |
| Frontend | React 19, Vite 7, Recharts                    |
| Database | SQLite 3                                      |

## Setup Instructions

### Backend

```bash
cd backend

# Create and activate virtual environment
# If python3-venv is available:
python3 -m venv venv
# Otherwise use virtualenv:
# pip install --break-system-packages virtualenv && virtualenv venv

source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run migrations
python manage.py migrate

# Seed sample data
python manage.py seed_data

# Start the server
python manage.py runserver
```

The backend runs on `http://localhost:8000`.

### Frontend

```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

The frontend runs on `http://localhost:5173` and proxies API requests to the backend.

## Completed Features

### Backend
- [x] Clean data models with proper constraints and relationships
  - ParkingFacility, ParkingZone, Device, TelemetryData, ParkingLog, Alert
  - Unique constraints for telemetry deduplication and active alert deduplication
- [x] `POST /api/telemetry/` — single telemetry ingestion with validation and deduplication
- [x] `POST /api/telemetry/bulk/` — bulk ingestion with per-record validation
- [x] `POST /api/parking-log/` — occupancy log ingestion
- [x] `GET /api/dashboard/summary/?date=YYYY-MM-DD` — full dashboard aggregates with zone breakdown
- [x] `GET /api/analytics/hourly/?date=YYYY-MM-DD&zone_id=X` — hourly usage time-series
- [x] `GET /api/alerts/` — list alerts with severity/acknowledged/type filters
- [x] `PATCH /api/alerts/{id}/acknowledge/` — acknowledge alerts
- [x] `GET /api/devices/` — device list with health scores
- [x] `GET /api/devices/{id}/` — single device detail
- [x] Alert detection (DEVICE_OFFLINE, HIGH_POWER, INVALID_DATA) with deduplication
- [x] Device health score computation (frequency, alerts, offline penalty)
- [x] Efficiency calculation per zone and facility
- [x] Seed data management command

### Frontend
- [x] Dashboard with summary cards, zone table, and hourly usage bar chart
- [x] Live Monitoring panel with device table, status badges, and health score bars
- [x] Alert Management panel with severity/status filters and acknowledge button
- [x] Reports page with facility/zone/date filters, sortable table, and CSV/Excel/PDF export
- [x] Auto-refresh every 10 seconds on Dashboard, Monitoring, and Alerts pages
- [x] Responsive sidebar navigation

## Incomplete Features

- [ ] WebSocket-based real-time updates (currently uses polling)
- [ ] User authentication and authorization
- [ ] Multiple facility support in the UI (backend supports it)

## What I'd Build Next

1. **WebSocket real-time updates** — Replace polling with Django Channels for instant updates
2. **Celery async processing** — Move alert detection and health score computation to background tasks
3. **Redis caching** — Cache dashboard summary and device list for faster responses
4. **User authentication** — JWT-based auth with role-based permissions
5. **Historical analytics** — Trend charts, weekly/monthly reports, predictive occupancy
6. **Mobile-responsive design** — Improve mobile layout with collapsible sidebar

## Business Logic Assumptions

### High Power Threshold: **2500W**
- Power is computed as: `voltage × current × power_factor`
- If computed power exceeds 2500W, a `HIGH_POWER` alert (severity: WARNING) is raised
- Alert is deduplicated: only one active HIGH_POWER alert per device at a time

### Device Offline Threshold: **2 minutes**
- If `now() - device.last_seen > 2 minutes`, a `DEVICE_OFFLINE` alert (severity: CRITICAL) is raised
- Checked after every telemetry ingestion
- Deduplicated per device

### Invalid Data Detection
- Triggered when: `voltage < 0`, `current < 0`, or `power_factor` not in `[0, 1.0]`
- Severity: INFO
- Deduplicated per device

### Device Health Score (0-100)

| Factor                         | Weight | Calculation                                              |
|--------------------------------|--------|----------------------------------------------------------|
| Telemetry frequency            | 40%    | `min(received_last_hour / 6, 1.0) × 40`                 |
| Active alert penalty           | 30%    | `min(active_alerts × 10, 30)` — subtracted               |
| Offline duration (last 24h)    | 30%    | `min(offline_minutes / 1440, 1.0) × 30` — subtracted     |

- Expected telemetry frequency: **6 per hour** (one every 10 minutes)
- Score is clamped to [0, 100]

### Efficiency Calculation
```
efficiency_pct = (actual_usage / daily_target) × 100
```
- `actual_usage` = count of ParkingLog entries with `is_occupied=True` for that date/zone
- `daily_target` = set on ParkingZone model (default: 100 if not specified)

### Active Devices
- Devices with `last_seen` within the last 5 minutes are considered "active"

## Scalability Answer

> *"What changes would you make if this system had 5,000 devices sending data every 10 seconds?"*

With 5,000 devices at 10-second intervals, we'd process **500,000 telemetry records per minute**. The current synchronous SQLite approach would not scale. Here's what I'd change:

### 1. Message Queue (Celery + Redis or Kafka)
- Decouple ingestion from processing: the API accepts telemetry and pushes to a queue
- Background workers handle alert detection, health score updates, and database writes
- This prevents API timeouts under load

### 2. Time-Series Database (TimescaleDB or InfluxDB)
- Replace SQLite with PostgreSQL + TimescaleDB extension
- Automatic partitioning of telemetry data by time
- Built-in time-based aggregations for hourly/daily analytics

### 3. Database Indexing & Write Batching
- Composite indexes on `(device_id, timestamp)` already defined
- Batch inserts using Django's `bulk_create()` with `ignore_conflicts=True`
- Write buffering: accumulate records in Redis and flush to DB in batches

### 4. Caching Layer (Redis)
- Cache dashboard summary with 10-second TTL (matching frontend poll interval)
- Cache device list and health scores
- Invalidate on telemetry ingestion

### 5. Horizontal Scaling
- Multiple API server instances behind a load balancer (Nginx/HAProxy)
- Stateless Django application — session data in Redis
- Database read replicas for query-heavy endpoints (dashboard, reports)

### 6. Connection Pooling
- Use PgBouncer for PostgreSQL connection pooling
- Reduce connection overhead with persistent connections

### 7. Real-Time Updates
- Replace polling with WebSockets (Django Channels) or Server-Sent Events
- Reduces unnecessary network traffic and provides instant updates

## API Reference

| Method | Endpoint                           | Description                    |
|--------|-------------------------------------|-------------------------------|
| POST   | `/api/telemetry/`                  | Single telemetry ingestion     |
| POST   | `/api/telemetry/bulk/`             | Bulk telemetry ingestion       |
| POST   | `/api/parking-log/`                | Create parking/occupancy log   |
| GET    | `/api/parking-logs/`               | List parking logs with filters |
| GET    | `/api/dashboard/summary/`          | Dashboard summary              |
| GET    | `/api/analytics/hourly/`           | Hourly usage time-series       |
| GET    | `/api/alerts/`                     | List alerts with filters       |
| PATCH  | `/api/alerts/{id}/acknowledge/`    | Acknowledge an alert           |
| GET    | `/api/devices/`                    | List all devices               |
| GET    | `/api/devices/{id}/`               | Device detail                  |
| GET    | `/api/dashboard/zones/`            | List zones                     |
| GET    | `/api/dashboard/facilities/`       | List facilities                |
