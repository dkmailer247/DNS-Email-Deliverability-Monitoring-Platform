"""
Scheduler for automated monitoring
Runs periodic checks on monitored domains
"""

import time
import logging
import schedule
from datetime import datetime
from monitors.dns_monitor import DNSMonitor
from monitors.email_monitor import EmailMonitor
from database.db import Database

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize components
db = Database()
dns_monitor = DNSMonitor()
email_monitor = EmailMonitor()


def check_all_monitored_domains():
    """Check all monitored domains"""
    logger.info("Starting scheduled check of all monitored domains")
    
    try:
        domains = db.get_all_domains()
        logger.info(f"Found {len(domains)} monitored domains")
        
        for domain_info in domains:
            domain = domain_info['domain']
            logger.info(f"Checking domain: {domain}")
            
            try:
                # Perform DNS check
                dns_results = dns_monitor.check_domain(domain)
                db.store_dns_check(domain, dns_results)
                logger.info(f"DNS check completed for {domain} - Score: {dns_results['health_score']}")
                
                # Perform email deliverability check
                email_results = email_monitor.check_deliverability(domain)
                db.store_email_check(domain, email_results)
                logger.info(f"Email check completed for {domain} - Score: {email_results['deliverability_score']}")
                
                # Check for issues and log warnings
                if dns_results['health_score'] < 70:
                    logger.warning(f"Domain {domain} has low DNS health score: {dns_results['health_score']}")
                
                if email_results['deliverability_score'] < 70:
                    logger.warning(f"Domain {domain} has low deliverability score: {email_results['deliverability_score']}")
                
            except Exception as e:
                logger.error(f"Error checking domain {domain}: {str(e)}")
                continue
        
        logger.info("Scheduled check completed")
        
    except Exception as e:
        logger.error(f"Error in scheduled check: {str(e)}")


def main():
    """Main scheduler loop"""
    logger.info("Starting DNS & Email Deliverability Monitoring Scheduler")
    
    # Schedule checks every 6 hours
    schedule.every(6).hours.do(check_all_monitored_domains)
    
    # Also run once at startup (after a short delay)
    schedule.every(30).seconds.do(check_all_monitored_domains).tag('startup')
    
    logger.info("Scheduler configured: checks will run every 6 hours")
    
    while True:
        try:
            schedule.run_pending()
            
            # Clear startup jobs after first run
            if schedule.get_jobs('startup'):
                schedule.clear('startup')
            
            time.sleep(60)  # Check every minute
            
        except KeyboardInterrupt:
            logger.info("Scheduler stopped by user")
            break
        except Exception as e:
            logger.error(f"Error in scheduler loop: {str(e)}")
            time.sleep(60)


if __name__ == '__main__':
    main()
