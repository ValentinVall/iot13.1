# InfluxDB Integration with Time-Series Analytics

**Practical Work 13.1** - IoT Time-Series Data Collection, Storage, and Visualization

## 📋 Project Overview

This project implements a complete **time-series analytics system** for IoT data monitoring using:
- **OpenHAB** 4.1.1 - IoT platform for device management
- **InfluxDB** 2.7 - Time-series database for metric storage
- **Grafana** 10.2 - Visualization and dashboard platform
- **Mosquitto** - MQTT message broker for device communication
- **Docker Compose** - Container orchestration

### 🎯 Objectives

✅ Collect 5+ IoT metrics (temperature, humidity, pressure, CO2, energy, power)  
✅ Implement InfluxDB persistence with multiple retention policies  
✅ Create continuous queries for hourly/daily/weekly aggregations  
✅ Build Grafana dashboards with 3+ chart types (line, gauge, stat)  
✅ Implement threshold-based alerting with webhook notifications  
✅ Full Docker orchestration for easy deployment  

---

## 🚀 Quick Start

### Prerequisites

- Docker 20.10+
- Docker Compose 2.0+
- 4GB RAM minimum
- 2GB free disk space

### Installation

1. **Clone/Download the project**
   ```bash
   cd 13.1
   ```

2. **Start all services**
   ```bash
   docker-compose up -d
   ```

3. **Wait for services to be ready** (2-3 minutes)
   ```bash
   docker-compose logs -f
   ```

4. **Access services**
   | Service | URL | Credentials |
   |---------|-----|-------------|
   | OpenHAB | http://localhost:8080 | admin / openhabpwd |
   | InfluxDB | http://localhost:8086 | admin / influxadmin123 |
   | Grafana | http://localhost:3000 | admin / admin |
   | MQTT | mqtt://localhost:1883 | anonymous |
   | Webhooks | http://localhost:5000 | (no auth) |

5. **Configure OpenHAB Persistence**
   - Navigate to: `http://localhost:8080/paper/settings`
   - Install "InfluxDB Persistence" addon
   - Verify persistence is active in logs

---

## 📊 System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    IoT Sensor Network                       │
│  (Temperature, Humidity, Energy, Security, CO2)             │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
            ┌──────────────────────┐
            │  MQTT Broker         │
            │  (Mosquitto 1883)    │
            └──────────┬───────────┘
                       │
        ┌──────────────┼──────────────┐
        │              │              │
        ▼              ▼              ▼
  ┌──────────┐  ┌──────────┐  ┌────────────┐
  │ OpenHAB  │  │ OpenHAB  │  │ OpenHAB    │
  │ Items    │  │ Rules    │  │ Persistence│
  │ (5+)     │  │ (Analytics)  │ (InfluxDB) │
  └────┬─────┘  └─────┬────┘  └──────┬─────┘
       │              │               │
       └──────────────┼───────────────┘
                      │
                      ▼
        ┌─────────────────────────────┐
        │  InfluxDB 2.7               │
        │  ├─ Raw Data (30d)          │
        │  ├─ Hourly Agg (365d)       │
        │  └─ Daily Agg (3650d)       │
        └──────────┬──────────────────┘
                   │
        ┌──────────┼──────────┐
        │          │          │
        ▼          ▼          ▼
  ┌──────────────────────────────────┐
  │      Grafana 10.2                │
  │  ├─ Overview Dashboard           │
  │  ├─ Analysis Dashboard           │
  │  └─ Alerts Dashboard             │
  └──────────┬───────────────────────┘
             │
             ▼
  ┌──────────────────────────────────┐
  │  Alert Rules & Webhooks          │
  │  ├─ Threshold Alerts             │
  │  ├─ Anomaly Detection            │
  │  └─ Webhook Receiver (Flask)     │
  └──────────────────────────────────┘
```

---

## 📁 Project Structure

```
13.1/
├── docker-compose.yml              # Container orchestration
├── README.md                        # This file
├── ARCHITECTURE.md                  # Detailed system design
├── METRICS_CATALOG.md               # All metrics reference
├── QUERY_EXAMPLES.md                # Flux/InfluxQL examples
│
├── openhab/conf/
│   ├── items/timeseries.items       # 5+ IoT metrics (11 items)
│   ├── persistence/influxdb.persist # Persistence strategies
│   ├── rules/analytics.rules        # Aggregation rules
│   └── sitemaps/                    # (Optional) UI layouts
│
├── influxdb/
│   ├── config/setup.sh              # Initialization script
│   └── data/                        # Persistent volume
│
├── grafana/provisioning/
│   ├── datasources/influxdb.yml     # InfluxDB connection
│   └── dashboards/
│       ├── overview.json            # Climate & Energy
│       ├── analysis.json            # Aggregations
│       └── alerts.json              # Security & Anomalies
│
├── mosquitto/
│   ├── config/mosquitto.conf        # MQTT configuration
│   ├── data/                        # Persistent messages
│   └── log/                         # Broker logs
│
└── webhook/
    ├── app.py                       # Flask alert receiver
    └── Dockerfile                   # Containerization
```

---

## 📊 Supported Metrics (11 Total)

### Climate Subsystem (5 items)
| Metric | Unit | Retention | Update Freq |
|--------|------|-----------|-------------|
| Indoor Temperature | °C | 30 days | Real-time |
| Indoor Humidity | % | 30 days | Real-time |
| Air Pressure | hPa | 30 days | Real-time |
| CO2 Level | ppm | 7 days | Real-time |
| Temp Average (24h) | °C | 1 year | Hourly |

### Energy Subsystem (4 items)
| Metric | Unit | Retention | Update Freq |
|--------|------|-----------|-------------|
| Main Power | kWh | 1 year | On change |
| Instant Power | W | 7 days | Real-time |
| HVAC Energy | kWh | 1 year | Hourly |
| Lighting Energy | kWh | 1 year | Hourly |

### Security Subsystem (3 items)
| Metric | Unit | Retention | Update Freq |
|--------|------|-----------|-------------|
| Front Door | OPEN/CLOSED | 90 days | On change |
| Back Door | OPEN/CLOSED | 90 days | On change |
| Motion Detection | % | 90 days | Real-time |

---

## 📈 Grafana Dashboards

### 1. **Overview Dashboard** (Real-time monitoring)
- **Line Chart**: Temperature trends
- **Gauge Chart**: Current humidity
- **Stat Panel**: Daily energy
- **Time-range selector**: 5m, 1h, 6h, 24h, 7d

### 2. **Analysis Dashboard** (Historical aggregations)
- **Bar Chart**: Hourly temperature averages
- **Bar Chart**: Daily energy consumption
- **Line Chart**: Weekly power trends

### 3. **Alerts Dashboard** (Security & anomalies)
- **Line Chart**: Motion detection
- **Stat Panels**: Door status
- **Line Charts**: Anomaly detection

---

## ⚙️ Technical Details

### Retention Policies
- **Raw bucket**: 30 days (current data)
- **Hourly bucket**: 365 days (aggregated hourly)
- **Daily bucket**: 3650 days (aggregated daily)

### Continuous Queries
- Hourly mean aggregation for climate data
- Daily sum aggregation for energy data
- Weekly statistics calculations

### Persistence Strategies
- **everyChange**: Real-time sensors
- **everyMinute**: Periodic snapshots
- **everyHour**: Aggregation triggers
- **everyDay**: Summary calculations

---

## 🚀 Deployment

```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Access Grafana
# http://localhost:3000 (admin/admin)

# Stop all services
docker-compose down
```

---

## 🧪 Testing

```bash
# Check MQTT connection
docker-compose exec mosquitto mosquitto_sub -t "home/#" -C 1

# View InfluxDB buckets
docker-compose exec influxdb influx bucket list --org OpenHAB

# Test webhook
curl -X POST http://localhost:5000/alert \
  -H "Content-Type: application/json" \
  -d '{}'
```

---

## 📞 Support

- OpenHAB Docs: https://www.openhab.org/docs/
- InfluxDB API: https://docs.influxdata.com/influxdb/latest/
- Grafana Docs: https://grafana.com/docs/grafana/

---

## 📄 License

Educational use for Practical Work 13.1

**Version**: 1.0.0 | **Status**: Complete ✅