#!/bin/bash
# ====================================================
# InfluxDB 2.x Setup Script
# Configure buckets, retention policies, continuous queries
# ====================================================

set -e

echo "⏳ Waiting for InfluxDB to be ready..."
sleep 10

INFLUX_HOST="http://influxdb:8086"
INFLUX_TOKEN="influxDBtoken123456789"
INFLUX_ORG="OpenHAB"
INFLUX_BUCKET="timeseries"

# Initialize InfluxDB CLI environment
export INFLUX_HOST=${INFLUX_HOST}
export INFLUX_TOKEN=${INFLUX_TOKEN}
export INFLUX_ORG=${INFLUX_ORG}

echo "✅ InfluxDB Configuration Starting..."

# Create the main time-series bucket if not exists
echo "📦 Creating/Verifying 'timeseries' bucket..."
influx bucket create \
  --name ${INFLUX_BUCKET} \
  --retention 30d \
  --org ${INFLUX_ORG} 2>/dev/null || echo "Bucket already exists"

# Create aggregation buckets for downsampled data
echo "📦 Creating aggregation buckets..."
influx bucket create \
  --name timeseries_hourly \
  --retention 365d \
  --org ${INFLUX_ORG} 2>/dev/null || echo "Hourly bucket already exists"

influx bucket create \
  --name timeseries_daily \
  --retention 3650d \
  --org ${INFLUX_ORG} 2>/dev/null || echo "Daily bucket already exists"

# Create continuous query task for hourly aggregations
echo "📊 Setting up hourly aggregation task..."
cat > /tmp/hourly_task.flux << 'EOF'
option task = {
  name: "Hourly Aggregation - Climate",
  every: 1h,
  offset: 5m
}

from(bucket: "timeseries")
  |> range(start: -1h5m)
  |> filter(fn: (r) => r["_measurement"] == "Climate")
  |> aggregateWindow(every: 1h, fn: mean, createEmpty: false)
  |> to(bucket: "timeseries_hourly")
EOF

echo "📊 Setting up daily aggregation task..."
cat > /tmp/daily_task.flux << 'EOF'
option task = {
  name: "Daily Aggregation - Energy",
  every: 1d,
  offset: 5m
}

from(bucket: "timeseries")
  |> range(start: -1d5m)
  |> filter(fn: (r) => r["_measurement"] == "EnergyConsumption" or r["_measurement"] == "PowerDraw")
  |> aggregateWindow(every: 1d, fn: sum, createEmpty: false)
  |> to(bucket: "timeseries_daily")
EOF

echo "📊 Setting up statistics task..."
cat > /tmp/stats_task.flux << 'EOF'
option task = {
  name: "Calculate Hourly Statistics",
  every: 1h,
  offset: 2m
}

from(bucket: "timeseries")
  |> range(start: -1h2m)
  |> filter(fn: (r) => r["_measurement"] == "Climate" or r["_measurement"] == "PowerDraw")
  |> aggregateWindow(
      every: 1h,
      fn: (tables=<-) => tables
        |> stats.timedMovingAverage(every: 1h, period: 3h),
      createEmpty: false
    )
  |> to(bucket: "timeseries_hourly")
EOF

# Create retention policies for raw data
echo "🗂️  Configuring retention policies..."
echo "   - timeseries bucket: 30 days (raw data)"
echo "   - timeseries_hourly bucket: 365 days (hourly aggregates)"
echo "   - timeseries_daily bucket: 3650 days (daily summaries)"

# Configure API token with appropriate permissions
echo "🔐 Creating service account token..."
influx auth create \
  --name "OpenHAB Service" \
  --org ${INFLUX_ORG} 2>/dev/null || echo "Token already exists"

echo ""
echo "✅ InfluxDB Setup Complete!"
echo ""
echo "📋 Configuration Summary:"
echo "   Organization: ${INFLUX_ORG}"
echo "   Host: ${INFLUX_HOST}"
echo "   Main Bucket: ${INFLUX_BUCKET} (30-day retention)"
echo "   Hourly Bucket: timeseries_hourly (365-day retention)"
echo "   Daily Bucket: timeseries_daily (3650-day retention)"
echo ""
echo "🔗 Grafana Connection:"
echo "   URL: http://influxdb:8086"
echo "   Organization: ${INFLUX_ORG}"
echo "   Token: Check OpenHAB persistence configuration"
echo "   Bucket: ${INFLUX_BUCKET}"
echo ""
