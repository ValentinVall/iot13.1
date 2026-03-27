# ====================================================
# Dockerfile for Grafana Alert Webhook Receiver
# Flask-based webhook for processing Grafana alerts
# ====================================================

FROM python:3.11-slim

LABEL maintainer="IoT Team"
LABEL description="Grafana Alert Webhook Receiver Service"

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Create log directory
RUN mkdir -p /var/log/webhook

# Copy application
COPY app.py .

# Install Python dependencies
RUN pip install --no-cache-dir \
    flask==3.0.0 \
    werkzeug==3.0.0

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
    CMD curl -f http://localhost:5000/health || exit 1

# Expose port
EXPOSE 5000

# Run application
CMD ["python", "app.py"]
