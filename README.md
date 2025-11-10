# DNS & Email Deliverability Monitoring Platform

A comprehensive monitoring platform for checking DNS records, email authentication (SPF, DKIM, DMARC), and email deliverability status. This platform helps ensure your domain is properly configured for email delivery and identifies potential issues that could affect email deliverability.

## Features

- **DNS Record Monitoring**: Check SPF, DMARC, MX, A, and TXT records
- **Email Deliverability Checks**: Verify DKIM, blacklist status, reverse DNS, and SMTP connectivity
- **Health Scoring**: Get instant health and deliverability scores (0-100)
- **Historical Tracking**: Store and retrieve historical check results
- **Automated Monitoring**: Schedule periodic checks for monitored domains
- **Web Dashboard**: User-friendly interface for running checks and viewing results
- **REST API**: Full API access for integration with other tools
- **Docker Support**: Easy deployment with Docker and Docker Compose

## Quick Start

### Prerequisites

- Python 3.9+ or Docker
- Internet connection for DNS queries

### Option 1: Run with Docker (Recommended)

```bash
# Clone the repository
git clone https://github.com/dkmailer247/DNS-Email-Deliverability-Monitoring-Platform.git
cd DNS-Email-Deliverability-Monitoring-Platform

# Start the services
docker-compose up -d

# Access the dashboard at http://localhost:5000
```

### Option 2: Run with Python

```bash
# Clone the repository
git clone https://github.com/dkmailer247/DNS-Email-Deliverability-Monitoring-Platform.git
cd DNS-Email-Deliverability-Monitoring-Platform

# Install dependencies
pip install -r requirements.txt

# Run the application
python app.py

# In another terminal, run the scheduler (optional)
python scheduler.py
```

Access the web dashboard at `http://localhost:5000`

## Usage

### Web Dashboard

1. Open your browser and navigate to `http://localhost:5000`
2. Enter a domain name (e.g., `example.com`)
3. Click one of the check buttons:
   - **Check DNS Records**: Verify SPF, DMARC, MX, and other DNS records
   - **Check Email Deliverability**: Check DKIM, blacklist status, and SMTP
   - **Full Check**: Run both DNS and email deliverability checks

### API Endpoints

#### Check DNS Records
```bash
GET /api/check/dns/{domain}

Example:
curl http://localhost:5000/api/check/dns/example.com
```

#### Check Email Deliverability
```bash
GET /api/check/email/{domain}

Example:
curl http://localhost:5000/api/check/email/example.com
```

#### Full Check (DNS + Email)
```bash
GET /api/check/full/{domain}

Example:
curl http://localhost:5000/api/check/full/example.com
```

#### Add Domain to Monitoring
```bash
POST /api/monitor/add
Content-Type: application/json

{
  "domain": "example.com"
}
```

#### Remove Domain from Monitoring
```bash
DELETE /api/monitor/remove/{domain}

Example:
curl -X DELETE http://localhost:5000/api/monitor/remove/example.com
```

#### List Monitored Domains
```bash
GET /api/domains

Example:
curl http://localhost:5000/api/domains
```

#### Get Check History
```bash
GET /api/history/{domain}?limit=10

Example:
curl http://localhost:5000/api/history/example.com?limit=10
```

## What Gets Checked

### DNS Checks

1. **SPF Record**: Sender Policy Framework for email authentication
   - Validates presence and format
   - Warns about multiple SPF records
   - Checks for excessive DNS lookups

2. **DMARC Record**: Domain-based Message Authentication, Reporting, and Conformance
   - Validates presence of DMARC policy
   - Checks policy strictness (p=reject, p=quarantine, p=none)

3. **MX Records**: Mail Exchange records
   - Lists all MX records with priorities
   - Validates proper configuration

4. **A Records**: IPv4 address records
   - Verifies domain resolves to IP addresses

5. **TXT Records**: Text records
   - Lists all TXT records for the domain

### Email Deliverability Checks

1. **DKIM Records**: DomainKeys Identified Mail
   - Checks common DKIM selectors
   - Validates DKIM record presence

2. **Blacklist Status**: Checks against major DNSBLs
   - Spamhaus ZEN
   - SpamCop
   - Barracuda
   - SORBS

3. **Reverse DNS (PTR)**: 
   - Validates reverse DNS configuration
   - Checks if PTR matches domain

4. **SMTP Connectivity**:
   - Tests connection to MX servers
   - Verifies SMTP port 25 accessibility
   - Captures SMTP banner

## Scoring System

### Health Score (DNS)

- **100**: Perfect DNS configuration
- **75-99**: Minor issues detected
- **50-74**: Significant issues that should be addressed
- **0-49**: Critical issues affecting email delivery

### Deliverability Score (Email)

- **100**: Excellent deliverability configuration
- **75-99**: Good configuration with minor improvements possible
- **50-74**: Issues detected that may affect deliverability
- **0-49**: Critical issues likely preventing email delivery

## Automated Monitoring

The scheduler automatically checks all monitored domains every 6 hours:

1. Add domains to monitoring via API or directly to the database
2. The scheduler will periodically check all monitored domains
3. Results are stored in the database
4. Warnings are logged for domains with low scores

## Project Structure

```
.
├── app.py                  # Main Flask application
├── scheduler.py            # Automated monitoring scheduler
├── requirements.txt        # Python dependencies
├── Dockerfile             # Docker image configuration
├── docker-compose.yml     # Docker Compose configuration
├── .env.example          # Environment variables template
├── .gitignore            # Git ignore rules
├── monitors/             # Monitoring modules
│   ├── __init__.py
│   ├── dns_monitor.py    # DNS checking logic
│   └── email_monitor.py  # Email deliverability logic
├── database/             # Database module
│   ├── __init__.py
│   └── db.py            # File-based storage
├── static/              # Frontend files
│   └── index.html       # Web dashboard
└── data/                # Stored check results (created at runtime)
```

## Configuration

Copy `.env.example` to `.env` and customize:

```bash
FLASK_APP=app.py
FLASK_ENV=development
SECRET_KEY=your-secret-key-here
PORT=5000
```

## Development

### Running Tests

```bash
# Install development dependencies
pip install -r requirements.txt

# Run the application in development mode
FLASK_ENV=development python app.py
```

### Adding New Checks

1. Add check method to appropriate monitor class (`dns_monitor.py` or `email_monitor.py`)
2. Update the main check method to include the new check
3. Update scoring calculation if needed
4. Update frontend to display new check results

## Security Considerations

- The platform performs DNS lookups and network connections
- No credentials or sensitive data are stored
- All checks are read-only operations
- Rate limiting should be implemented for production use
- SMTP connections are made to port 25 (may be blocked on some networks)

## Limitations

- DKIM checks only test common selectors (custom selectors may not be detected)
- Blacklist checks cover major DNSBLs but not all lists
- SMTP connectivity checks connection only, not authentication
- Historical data is stored locally (consider external database for production)

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

This project is open source and available under the MIT License.

## Support

For issues, questions, or contributions, please visit the [GitHub repository](https://github.com/dkmailer247/DNS-Email-Deliverability-Monitoring-Platform).

## Roadmap

- [ ] Add email alerting for low scores
- [ ] Implement trend analysis
- [ ] Add more blacklist checks
- [ ] Support for custom DKIM selectors
- [ ] Integration with external monitoring services
- [ ] Multi-language support
- [ ] Export reports as PDF
- [ ] API rate limiting
- [ ] User authentication
- [ ] Team collaboration features
