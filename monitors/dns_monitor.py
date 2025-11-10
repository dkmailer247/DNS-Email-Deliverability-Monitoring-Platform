"""
DNS Monitor Module
Checks SPF, DKIM, DMARC, and other DNS records
"""

import dns.resolver
import logging
from datetime import datetime

logger = logging.getLogger(__name__)


class DNSMonitor:
    """Monitor DNS records for email deliverability"""
    
    def __init__(self):
        self.resolver = dns.resolver.Resolver()
        self.resolver.timeout = 10
        self.resolver.lifetime = 10
    
    def check_domain(self, domain):
        """Perform comprehensive DNS checks on a domain"""
        results = {
            'domain': domain,
            'timestamp': datetime.utcnow().isoformat(),
            'checks': {}
        }
        
        # Check SPF
        results['checks']['spf'] = self._check_spf(domain)
        
        # Check DMARC
        results['checks']['dmarc'] = self._check_dmarc(domain)
        
        # Check MX records
        results['checks']['mx'] = self._check_mx(domain)
        
        # Check A record
        results['checks']['a_record'] = self._check_a_record(domain)
        
        # Check TXT records
        results['checks']['txt_records'] = self._check_txt_records(domain)
        
        # Calculate overall health score
        results['health_score'] = self._calculate_health_score(results['checks'])
        
        return results
    
    def _check_spf(self, domain):
        """Check SPF record"""
        try:
            answers = self.resolver.resolve(domain, 'TXT')
            spf_records = [str(rdata) for rdata in answers if 'v=spf1' in str(rdata)]
            
            if not spf_records:
                return {
                    'status': 'missing',
                    'message': 'No SPF record found',
                    'record': None,
                    'severity': 'high'
                }
            
            if len(spf_records) > 1:
                return {
                    'status': 'error',
                    'message': 'Multiple SPF records found (should only have one)',
                    'record': spf_records,
                    'severity': 'high'
                }
            
            spf_record = spf_records[0].strip('"')
            
            # Basic SPF validation
            if spf_record.count(' ') > 10:
                severity = 'medium'
                message = 'SPF record found but may have too many DNS lookups'
            else:
                severity = 'low'
                message = 'SPF record found and appears valid'
            
            return {
                'status': 'present',
                'message': message,
                'record': spf_record,
                'severity': severity
            }
        except dns.resolver.NXDOMAIN:
            return {
                'status': 'error',
                'message': 'Domain does not exist',
                'record': None,
                'severity': 'critical'
            }
        except dns.resolver.NoAnswer:
            return {
                'status': 'missing',
                'message': 'No SPF record found',
                'record': None,
                'severity': 'high'
            }
        except Exception as e:
            logger.error(f"Error checking SPF for {domain}: {str(e)}")
            return {
                'status': 'error',
                'message': f'Error checking SPF: {str(e)}',
                'record': None,
                'severity': 'high'
            }
    
    def _check_dmarc(self, domain):
        """Check DMARC record"""
        try:
            dmarc_domain = f'_dmarc.{domain}'
            answers = self.resolver.resolve(dmarc_domain, 'TXT')
            dmarc_records = [str(rdata) for rdata in answers if 'v=DMARC1' in str(rdata)]
            
            if not dmarc_records:
                return {
                    'status': 'missing',
                    'message': 'No DMARC record found',
                    'record': None,
                    'severity': 'high'
                }
            
            dmarc_record = dmarc_records[0].strip('"')
            
            # Check for strict policy
            if 'p=reject' in dmarc_record or 'p=quarantine' in dmarc_record:
                severity = 'low'
                message = 'DMARC record found with strict policy'
            else:
                severity = 'medium'
                message = 'DMARC record found but policy is not strict (consider p=reject or p=quarantine)'
            
            return {
                'status': 'present',
                'message': message,
                'record': dmarc_record,
                'severity': severity
            }
        except (dns.resolver.NXDOMAIN, dns.resolver.NoAnswer):
            return {
                'status': 'missing',
                'message': 'No DMARC record found',
                'record': None,
                'severity': 'high'
            }
        except Exception as e:
            logger.error(f"Error checking DMARC for {domain}: {str(e)}")
            return {
                'status': 'error',
                'message': f'Error checking DMARC: {str(e)}',
                'record': None,
                'severity': 'high'
            }
    
    def _check_mx(self, domain):
        """Check MX records"""
        try:
            answers = self.resolver.resolve(domain, 'MX')
            mx_records = []
            
            for rdata in answers:
                mx_records.append({
                    'priority': rdata.preference,
                    'host': str(rdata.exchange)
                })
            
            # Sort by priority
            mx_records.sort(key=lambda x: x['priority'])
            
            if not mx_records:
                return {
                    'status': 'missing',
                    'message': 'No MX records found',
                    'records': [],
                    'severity': 'critical'
                }
            
            return {
                'status': 'present',
                'message': f'Found {len(mx_records)} MX record(s)',
                'records': mx_records,
                'severity': 'low'
            }
        except (dns.resolver.NXDOMAIN, dns.resolver.NoAnswer):
            return {
                'status': 'missing',
                'message': 'No MX records found',
                'records': [],
                'severity': 'critical'
            }
        except Exception as e:
            logger.error(f"Error checking MX for {domain}: {str(e)}")
            return {
                'status': 'error',
                'message': f'Error checking MX: {str(e)}',
                'records': [],
                'severity': 'high'
            }
    
    def _check_a_record(self, domain):
        """Check A record"""
        try:
            answers = self.resolver.resolve(domain, 'A')
            a_records = [str(rdata) for rdata in answers]
            
            return {
                'status': 'present',
                'message': f'Found {len(a_records)} A record(s)',
                'records': a_records,
                'severity': 'low'
            }
        except (dns.resolver.NXDOMAIN, dns.resolver.NoAnswer):
            return {
                'status': 'missing',
                'message': 'No A records found',
                'records': [],
                'severity': 'medium'
            }
        except Exception as e:
            logger.error(f"Error checking A record for {domain}: {str(e)}")
            return {
                'status': 'error',
                'message': f'Error checking A record: {str(e)}',
                'records': [],
                'severity': 'medium'
            }
    
    def _check_txt_records(self, domain):
        """Check all TXT records"""
        try:
            answers = self.resolver.resolve(domain, 'TXT')
            txt_records = [str(rdata).strip('"') for rdata in answers]
            
            return {
                'status': 'present',
                'message': f'Found {len(txt_records)} TXT record(s)',
                'records': txt_records,
                'severity': 'low'
            }
        except (dns.resolver.NXDOMAIN, dns.resolver.NoAnswer):
            return {
                'status': 'missing',
                'message': 'No TXT records found',
                'records': [],
                'severity': 'low'
            }
        except Exception as e:
            logger.error(f"Error checking TXT records for {domain}: {str(e)}")
            return {
                'status': 'error',
                'message': f'Error checking TXT records: {str(e)}',
                'records': [],
                'severity': 'low'
            }
    
    def _calculate_health_score(self, checks):
        """Calculate overall health score based on checks"""
        score = 100
        
        severity_weights = {
            'critical': 40,
            'high': 25,
            'medium': 10,
            'low': 0
        }
        
        for check_name, check_result in checks.items():
            severity = check_result.get('severity', 'low')
            if check_result['status'] in ['missing', 'error']:
                score -= severity_weights.get(severity, 0)
        
        return max(0, min(100, score))
