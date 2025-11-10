"""
Database Module
Simple file-based storage for monitoring data
"""

import json
import os
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class Database:
    """Simple JSON file-based database for monitoring data"""
    
    def __init__(self, data_dir='data'):
        self.data_dir = data_dir
        self._ensure_data_dir()
    
    def _ensure_data_dir(self):
        """Ensure data directory exists"""
        if not os.path.exists(self.data_dir):
            os.makedirs(self.data_dir)
            logger.info(f"Created data directory: {self.data_dir}")
    
    def _get_domain_file(self, domain):
        """Get file path for domain data
        
        Security: Domain names are validated against a strict regex pattern
        to prevent path traversal attacks. Only alphanumeric characters, dots,
        and hyphens are allowed, and path separators are explicitly rejected.
        """
        # Sanitize domain name to prevent path traversal
        import re
        # Only allow alphanumeric, dots, and hyphens in domain names
        if not re.match(r'^[a-zA-Z0-9.-]+$', domain):
            raise ValueError("Invalid domain name format")
        # Prevent path traversal
        if '..' in domain or '/' in domain or '\\' in domain:
            raise ValueError("Invalid domain name format")
        safe_domain = domain.replace('.', '_')
        return os.path.join(self.data_dir, f'{safe_domain}.json')
    
    def _load_domain_data(self, domain):
        """Load data for a domain"""
        file_path = self._get_domain_file(domain)
        
        if not os.path.exists(file_path):
            return {
                'domain': domain,
                'monitored': False,
                'checks': []
            }
        
        try:
            with open(file_path, 'r') as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Error loading data for {domain}: {str(e)}")
            return {
                'domain': domain,
                'monitored': False,
                'checks': []
            }
    
    def _save_domain_data(self, domain, data):
        """Save data for a domain"""
        file_path = self._get_domain_file(domain)
        
        try:
            with open(file_path, 'w') as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            logger.error(f"Error saving data for {domain}: {str(e)}")
            raise
    
    def store_dns_check(self, domain, results):
        """Store DNS check results"""
        data = self._load_domain_data(domain)
        
        check_entry = {
            'type': 'dns',
            'timestamp': datetime.utcnow().isoformat(),
            'results': results
        }
        
        data['checks'].append(check_entry)
        
        # Keep only last 100 checks
        data['checks'] = data['checks'][-100:]
        
        self._save_domain_data(domain, data)
    
    def store_email_check(self, domain, results):
        """Store email deliverability check results"""
        data = self._load_domain_data(domain)
        
        check_entry = {
            'type': 'email',
            'timestamp': datetime.utcnow().isoformat(),
            'results': results
        }
        
        data['checks'].append(check_entry)
        
        # Keep only last 100 checks
        data['checks'] = data['checks'][-100:]
        
        self._save_domain_data(domain, data)
    
    def store_full_check(self, domain, results):
        """Store full check results"""
        data = self._load_domain_data(domain)
        
        check_entry = {
            'type': 'full',
            'timestamp': datetime.utcnow().isoformat(),
            'results': results
        }
        
        data['checks'].append(check_entry)
        
        # Keep only last 100 checks
        data['checks'] = data['checks'][-100:]
        
        self._save_domain_data(domain, data)
    
    def get_check_history(self, domain, limit=10):
        """Get check history for a domain"""
        data = self._load_domain_data(domain)
        
        # Return last N checks
        return data['checks'][-limit:]
    
    def add_monitored_domain(self, domain):
        """Add a domain to monitoring list"""
        data = self._load_domain_data(domain)
        data['monitored'] = True
        data['added_at'] = datetime.utcnow().isoformat()
        self._save_domain_data(domain, data)
    
    def remove_monitored_domain(self, domain):
        """Remove a domain from monitoring list"""
        data = self._load_domain_data(domain)
        data['monitored'] = False
        data['removed_at'] = datetime.utcnow().isoformat()
        self._save_domain_data(domain, data)
    
    def get_all_domains(self):
        """Get all monitored domains"""
        domains = []
        
        if not os.path.exists(self.data_dir):
            return domains
        
        for filename in os.listdir(self.data_dir):
            if filename.endswith('.json'):
                domain = filename.replace('_', '.').replace('.json', '')
                data = self._load_domain_data(domain)
                
                if data.get('monitored', False):
                    domains.append({
                        'domain': domain,
                        'added_at': data.get('added_at'),
                        'last_check': data['checks'][-1]['timestamp'] if data['checks'] else None,
                        'total_checks': len(data['checks'])
                    })
        
        return domains
