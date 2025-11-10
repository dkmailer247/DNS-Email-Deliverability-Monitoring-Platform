"""
DNS & Email Deliverability Monitoring Platform
Main Flask application
"""

import os
from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS
from dotenv import load_dotenv
from datetime import datetime
import logging

# Import monitoring modules
from monitors.dns_monitor import DNSMonitor
from monitors.email_monitor import EmailMonitor
from database.db import Database

# Load environment variables
load_dotenv()

# Initialize Flask app
app = Flask(__name__, static_folder='static')
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-secret-key')
CORS(app)

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize database
db = Database()

# Initialize monitors
dns_monitor = DNSMonitor()
email_monitor = EmailMonitor()


@app.route('/')
def index():
    """Serve the frontend dashboard"""
    return send_from_directory('static', 'index.html')


@app.route('/api/health')
def health():
    """Detailed health check"""
    return jsonify({
        'status': 'healthy',
        'services': {
            'api': 'running',
            'dns_monitor': 'active',
            'email_monitor': 'active'
        },
        'timestamp': datetime.utcnow().isoformat()
    })


@app.route('/api/check/dns/<domain>', methods=['GET'])
def check_dns(domain):
    """Check DNS records for a domain"""
    try:
        logger.info(f"Checking DNS records for domain: {domain}")
        results = dns_monitor.check_domain(domain)
        
        # Store results in database
        db.store_dns_check(domain, results)
        
        return jsonify({
            'success': True,
            'domain': domain,
            'results': results,
            'timestamp': datetime.utcnow().isoformat()
        })
    except ValueError as e:
        # Log the full error but return sanitized message
        logger.error(f"Validation error checking DNS for {domain}: {str(e)}")
        return jsonify({
            'success': False,
            'error': 'Invalid domain name format'
        }), 400
    except Exception as e:
        logger.error(f"Error checking DNS for {domain}: {str(e)}")
        return jsonify({
            'success': False,
            'error': 'An error occurred while checking DNS records'
        }), 500


@app.route('/api/check/email/<domain>', methods=['GET'])
def check_email_deliverability(domain):
    """Check email deliverability for a domain"""
    try:
        logger.info(f"Checking email deliverability for domain: {domain}")
        results = email_monitor.check_deliverability(domain)
        
        # Store results in database
        db.store_email_check(domain, results)
        
        return jsonify({
            'success': True,
            'domain': domain,
            'results': results,
            'timestamp': datetime.utcnow().isoformat()
        })
    except ValueError as e:
        logger.error(f"Validation error checking email deliverability for {domain}: {str(e)}")
        return jsonify({
            'success': False,
            'error': 'Invalid domain name format'
        }), 400
    except Exception as e:
        logger.error(f"Error checking email deliverability for {domain}: {str(e)}")
        return jsonify({
            'success': False,
            'error': 'An error occurred while checking email deliverability'
        }), 500


@app.route('/api/check/full/<domain>', methods=['GET'])
def check_full(domain):
    """Perform full DNS and email deliverability check"""
    try:
        logger.info(f"Performing full check for domain: {domain}")
        
        dns_results = dns_monitor.check_domain(domain)
        email_results = email_monitor.check_deliverability(domain)
        
        combined_results = {
            'dns': dns_results,
            'email': email_results
        }
        
        # Store results
        db.store_full_check(domain, combined_results)
        
        return jsonify({
            'success': True,
            'domain': domain,
            'results': combined_results,
            'timestamp': datetime.utcnow().isoformat()
        })
    except ValueError as e:
        logger.error(f"Validation error performing full check for {domain}: {str(e)}")
        return jsonify({
            'success': False,
            'error': 'Invalid domain name format'
        }), 400
    except Exception as e:
        logger.error(f"Error performing full check for {domain}: {str(e)}")
        return jsonify({
            'success': False,
            'error': 'An error occurred while performing the check'
        }), 500


@app.route('/api/history/<domain>', methods=['GET'])
def get_history(domain):
    """Get historical check results for a domain"""
    try:
        limit = request.args.get('limit', 10, type=int)
        history = db.get_check_history(domain, limit)
        
        return jsonify({
            'success': True,
            'domain': domain,
            'history': history
        })
    except ValueError as e:
        logger.error(f"Validation error retrieving history for {domain}: {str(e)}")
        return jsonify({
            'success': False,
            'error': 'Invalid domain name format'
        }), 400
    except Exception as e:
        logger.error(f"Error retrieving history for {domain}: {str(e)}")
        return jsonify({
            'success': False,
            'error': 'An error occurred while retrieving history'
        }), 500


@app.route('/api/domains', methods=['GET'])
def list_domains():
    """List all monitored domains"""
    try:
        domains = db.get_all_domains()
        return jsonify({
            'success': True,
            'domains': domains
        })
    except Exception as e:
        logger.error(f"Error listing domains: {str(e)}")
        return jsonify({
            'success': False,
            'error': 'An error occurred while listing domains'
        }), 500


@app.route('/api/monitor/add', methods=['POST'])
def add_monitor():
    """Add a domain to monitoring"""
    try:
        data = request.get_json()
        domain = data.get('domain')
        
        if not domain:
            return jsonify({
                'success': False,
                'error': 'Domain is required'
            }), 400
        
        db.add_monitored_domain(domain)
        
        return jsonify({
            'success': True,
            'message': f'Domain {domain} added to monitoring',
            'domain': domain
        })
    except ValueError as e:
        logger.error(f"Validation error adding domain to monitoring: {str(e)}")
        return jsonify({
            'success': False,
            'error': 'Invalid domain name format'
        }), 400
    except Exception as e:
        logger.error(f"Error adding domain to monitoring: {str(e)}")
        return jsonify({
            'success': False,
            'error': 'An error occurred while adding domain to monitoring'
        }), 500


@app.route('/api/monitor/remove/<domain>', methods=['DELETE'])
def remove_monitor(domain):
    """Remove a domain from monitoring"""
    try:
        db.remove_monitored_domain(domain)
        
        return jsonify({
            'success': True,
            'message': f'Domain {domain} removed from monitoring'
        })
    except ValueError as e:
        logger.error(f"Validation error removing domain from monitoring: {str(e)}")
        return jsonify({
            'success': False,
            'error': 'Invalid domain name format'
        }), 400
    except Exception as e:
        logger.error(f"Error removing domain from monitoring: {str(e)}")
        return jsonify({
            'success': False,
            'error': 'An error occurred while removing domain from monitoring'
        }), 500


if __name__ == '__main__':
    port = int(os.getenv('PORT', 5000))
    debug_mode = os.getenv('FLASK_ENV', 'production') == 'development'
    
    if debug_mode:
        logger.warning("Running in debug mode - DO NOT use in production!")
    
    app.run(host='0.0.0.0', port=port, debug=debug_mode)
