"""
Email Monitor Module
Checks email deliverability and authentication
"""

import dns.resolver
import logging
from datetime import datetime
import socket

logger = logging.getLogger(__name__)


class EmailMonitor:
    """Monitor email deliverability metrics"""
    
    def __init__(self):
        self.resolver = dns.resolver.Resolver()
        self.resolver.timeout = 10
        self.resolver.lifetime = 10
    
    def check_deliverability(self, domain):
        """Check email deliverability for a domain"""
        results = {
            'domain': domain,
            'timestamp': datetime.utcnow().isoformat(),
            'checks': {}
        }
        
        # Check DKIM selector (common selectors)
        results['checks']['dkim'] = self._check_dkim(domain)
        
        # Check blacklist status
        results['checks']['blacklist'] = self._check_blacklist(domain)
        
        # Check reverse DNS
        results['checks']['reverse_dns'] = self._check_reverse_dns(domain)
        
        # Check SMTP connectivity
        results['checks']['smtp'] = self._check_smtp(domain)
        
        # Calculate deliverability score
        results['deliverability_score'] = self._calculate_deliverability_score(results['checks'])
        
        return results
    
    def _check_dkim(self, domain):
        """Check common DKIM selectors"""
        common_selectors = [
            'default', 'google', 'k1', 's1', 's2', 
            'selector1', 'selector2', 'mail', 'dkim'
        ]
        
        found_selectors = []
        
        for selector in common_selectors:
            try:
                dkim_domain = f'{selector}._domainkey.{domain}'
                answers = self.resolver.resolve(dkim_domain, 'TXT')
                
                for rdata in answers:
                    record = str(rdata).strip('"')
                    if 'v=DKIM1' in record or 'p=' in record:
                        found_selectors.append({
                            'selector': selector,
                            'record': record
                        })
            except (dns.resolver.NXDOMAIN, dns.resolver.NoAnswer):
                continue
            except Exception as e:
                logger.debug(f"Error checking DKIM selector {selector} for {domain}: {str(e)}")
                continue
        
        if found_selectors:
            return {
                'status': 'present',
                'message': f'Found {len(found_selectors)} DKIM selector(s)',
                'selectors': found_selectors,
                'severity': 'low'
            }
        else:
            return {
                'status': 'missing',
                'message': 'No DKIM records found for common selectors',
                'selectors': [],
                'severity': 'medium',
                'note': 'DKIM may be configured with custom selectors'
            }
    
    def _check_blacklist(self, domain):
        """Check if domain/IP is on common blacklists"""
        # Get IP addresses for the domain
        try:
            answers = self.resolver.resolve(domain, 'A')
            ips = [str(rdata) for rdata in answers]
        except Exception:
            return {
                'status': 'unknown',
                'message': 'Could not resolve domain to IP',
                'listed': False,
                'severity': 'low'
            }
        
        # Common DNSBLs to check
        blacklists = [
            'zen.spamhaus.org',
            'bl.spamcop.net',
            'b.barracudacentral.org',
            'dnsbl.sorbs.net'
        ]
        
        listings = []
        
        for ip in ips[:1]:  # Check first IP only to avoid too many queries
            # Reverse IP for DNSBL lookup
            reversed_ip = '.'.join(reversed(ip.split('.')))
            
            for bl in blacklists:
                try:
                    query = f'{reversed_ip}.{bl}'
                    self.resolver.resolve(query, 'A')
                    # If we get here, the IP is listed
                    listings.append({
                        'ip': ip,
                        'blacklist': bl,
                        'listed': True
                    })
                except (dns.resolver.NXDOMAIN, dns.resolver.NoAnswer):
                    # Not listed (this is good)
                    pass
                except Exception as e:
                    logger.debug(f"Error checking blacklist {bl} for {ip}: {str(e)}")
        
        if listings:
            return {
                'status': 'listed',
                'message': f'IP listed on {len(listings)} blacklist(s)',
                'listings': listings,
                'severity': 'critical'
            }
        else:
            return {
                'status': 'clean',
                'message': 'IP not found on checked blacklists',
                'listings': [],
                'severity': 'low'
            }
    
    def _check_reverse_dns(self, domain):
        """Check reverse DNS (PTR record)"""
        try:
            # Get A record
            answers = self.resolver.resolve(domain, 'A')
            ip = str(answers[0])
            
            # Try to get PTR record
            try:
                reversed_ip = '.'.join(reversed(ip.split('.')))
                ptr_query = f'{reversed_ip}.in-addr.arpa'
                ptr_answers = self.resolver.resolve(ptr_query, 'PTR')
                ptr_records = [str(rdata) for rdata in ptr_answers]
                
                # Check if PTR matches domain
                matches = any(domain in ptr for ptr in ptr_records)
                
                return {
                    'status': 'present',
                    'message': 'Reverse DNS configured' + (' and matches domain' if matches else ' but does not match domain'),
                    'ip': ip,
                    'ptr_records': ptr_records,
                    'matches': matches,
                    'severity': 'low' if matches else 'medium'
                }
            except (dns.resolver.NXDOMAIN, dns.resolver.NoAnswer):
                return {
                    'status': 'missing',
                    'message': 'No reverse DNS (PTR) record found',
                    'ip': ip,
                    'ptr_records': [],
                    'severity': 'medium'
                }
        except Exception as e:
            logger.error(f"Error checking reverse DNS for {domain}: {str(e)}")
            return {
                'status': 'error',
                'message': f'Error checking reverse DNS: {str(e)}',
                'severity': 'low'
            }
    
    def _check_smtp(self, domain):
        """Check SMTP server connectivity"""
        try:
            # Get MX records
            answers = self.resolver.resolve(domain, 'MX')
            mx_records = [(rdata.preference, str(rdata.exchange)) for rdata in answers]
            
            if not mx_records:
                return {
                    'status': 'missing',
                    'message': 'No MX records found',
                    'severity': 'critical'
                }
            
            # Sort by priority and try to connect to first MX
            mx_records.sort()
            mx_host = mx_records[0][1].rstrip('.')
            
            # Try SMTP connection
            try:
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                sock.settimeout(10)
                sock.connect((mx_host, 25))
                banner = sock.recv(1024).decode('utf-8', errors='ignore')
                sock.close()
                
                return {
                    'status': 'reachable',
                    'message': f'SMTP server {mx_host} is reachable',
                    'mx_host': mx_host,
                    'banner': banner.strip(),
                    'severity': 'low'
                }
            except socket.timeout:
                return {
                    'status': 'timeout',
                    'message': f'SMTP server {mx_host} connection timed out',
                    'mx_host': mx_host,
                    'severity': 'high'
                }
            except socket.error as e:
                return {
                    'status': 'unreachable',
                    'message': f'SMTP server {mx_host} is unreachable: {str(e)}',
                    'mx_host': mx_host,
                    'severity': 'high'
                }
        except Exception as e:
            logger.error(f"Error checking SMTP for {domain}: {str(e)}")
            return {
                'status': 'error',
                'message': f'Error checking SMTP: {str(e)}',
                'severity': 'high'
            }
    
    def _calculate_deliverability_score(self, checks):
        """Calculate deliverability score"""
        score = 100
        
        severity_weights = {
            'critical': 40,
            'high': 25,
            'medium': 10,
            'low': 0
        }
        
        for check_name, check_result in checks.items():
            severity = check_result.get('severity', 'low')
            if check_result['status'] in ['missing', 'error', 'unreachable', 'listed', 'timeout']:
                score -= severity_weights.get(severity, 0)
        
        return max(0, min(100, score))
