#!/usr/bin/env python3
# ====================================================
# Grafana Alert Webhook Receiver
# Flask application for receiving and processing alerts
# ====================================================

from flask import Flask, request, jsonify
from datetime import datetime
import json
import logging
import os
from pathlib import Path

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('/var/log/webhook/alerts.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

app = Flask(__name__)

# Create log directory if it doesn't exist
Path('/var/log/webhook').mkdir(parents=True, exist_ok=True)


@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({'status': 'ok', 'timestamp': datetime.now().isoformat()}), 200


@app.route('/alert', methods=['POST'])
def receive_alert():
    """
    Receive Grafana alerts and process them
    Expected format: Grafana unified alerting webhook payload
    """
    try:
        payload = request.get_json()
        
        if not payload:
            logger.warning("Received empty alert payload")
            return jsonify({'error': 'Empty payload'}), 400
        
        logger.info(f"🔔 Received alert: {json.dumps(payload, indent=2)}")
        
        # Extract alert details
        alerts = payload.get('alerts', [])
        status = payload.get('status', 'unknown')
        
        for alert in alerts:
            alert_status = alert.get('status', 'unknown')
            labels = alert.get('labels', {})
            annotations = alert.get('annotations', {})
            
            # Log alert information
            alert_info = {
                'timestamp': datetime.now().isoformat(),
                'status': alert_status,
                'alertname': labels.get('alertname', 'Unknown'),
                'severity': labels.get('severity', 'unknown'),
                'instance': labels.get('instance', 'N/A'),
                'title': annotations.get('summary', annotations.get('title', 'No title')),
                'description': annotations.get('description', 'No description'),
                'runbook_url': annotations.get('runbook_url', 'N/A')
            }
            
            # Log to file
            with open('/var/log/webhook/alerts.log', 'a') as f:
                f.write(json.dumps(alert_info) + '\n')
            
            # Process alert based on severity
            if alert_status.lower() == 'firing':
                process_firing_alert(alert_info)
            elif alert_status.lower() == 'resolved':
                process_resolved_alert(alert_info)
        
        return jsonify({'message': 'Alerts received and processed', 'count': len(alerts)}), 200
    
    except Exception as e:
        logger.error(f"❌ Error processing alert: {str(e)}", exc_info=True)
        return jsonify({'error': str(e)}), 500


def process_firing_alert(alert_info):
    """Process a firing alert"""
    severity = alert_info.get('severity', 'unknown').upper()
    
    log_message = f"🚨 ALERT FIRING [{severity}]: {alert_info['alertname']} - {alert_info['title']}"
    logger.warning(log_message)
    
    # Simulate sending to different channels based on severity
    if severity in ['CRITICAL', 'FATAL']:
        logger.critical(f"CRITICAL ALERT: {alert_info['description']}")
        # In production, send urgent notification (email, SMS, etc.)
    elif severity == 'WARNING':
        logger.warning(f"WARNING ALERT: {alert_info['description']}")
        # In production, send warning notification
    else:
        logger.info(f"INFO ALERT: {alert_info['description']}")


def process_resolved_alert(alert_info):
    """Process a resolved alert"""
    log_message = f"✅ ALERT RESOLVED: {alert_info['alertname']} - {alert_info['title']}"
    logger.info(log_message)


@app.route('/alerts/history', methods=['GET'])
def get_alerts_history():
    """Retrieve alert history"""
    try:
        limit = request.args.get('limit', 100, type=int)
        
        alerts = []
        if Path('/var/log/webhook/alerts.log').exists():
            with open('/var/log/webhook/alerts.log', 'r') as f:
                lines = f.readlines()
                # Get last 'limit' alerts
                for line in lines[-limit:]:
                    try:
                        alerts.append(json.loads(line))
                    except json.JSONDecodeError:
                        continue
        
        return jsonify({
            'count': len(alerts),
            'alerts': alerts
        }), 200
    except Exception as e:
        logger.error(f"Error retrieving alert history: {str(e)}")
        return jsonify({'error': str(e)}), 500


@app.route('/alerts/stats', methods=['GET'])
def get_alert_stats():
    """Get alert statistics"""
    try:
        stats = {
            'total': 0,
            'firing': 0,
            'resolved': 0,
            'by_severity': {}
        }
        
        if Path('/var/log/webhook/alerts.log').exists():
            with open('/var/log/webhook/alerts.log', 'r') as f:
                for line in f:
                    try:
                        alert = json.loads(line)
                        stats['total'] += 1
                        
                        status = alert.get('status', 'unknown')
                        if status == 'firing':
                            stats['firing'] += 1
                        elif status == 'resolved':
                            stats['resolved'] += 1
                        
                        severity = alert.get('severity', 'unknown')
                        stats['by_severity'][severity] = stats['by_severity'].get(severity, 0) + 1
                    except json.JSONDecodeError:
                        continue
        
        return jsonify(stats), 200
    except Exception as e:
        logger.error(f"Error retrieving alert stats: {str(e)}")
        return jsonify({'error': str(e)}), 500


@app.route('/ping', methods=['GET'])
def ping():
    """Simple ping endpoint"""
    return jsonify({
        'message': 'pong',
        'timestamp': datetime.now().isoformat(),
        'version': '1.0.0'
    }), 200


@app.errorhandler(404)
def not_found(e):
    """Handle 404 errors"""
    return jsonify({'error': 'Not found'}), 404


@app.errorhandler(500)
def internal_error(e):
    """Handle 500 errors"""
    logger.error(f"Internal server error: {str(e)}")
    return jsonify({'error': 'Internal server error'}), 500


if __name__ == '__main__':
    logger.info("🚀 Starting Grafana Alert Webhook Receiver...")
    logger.info(f"📡 Listening on 0.0.0.0:5000")
    logger.info(f"   Health check: GET /health")
    logger.info(f"   Alert receiver: POST /alert")
    logger.info(f"   Alert history: GET /alerts/history")
    logger.info(f"   Alert stats: GET /alerts/stats")
    logger.info(f"   Ping: GET /ping")
    
    app.run(host='0.0.0.0', port=5000, debug=False, threaded=True)
