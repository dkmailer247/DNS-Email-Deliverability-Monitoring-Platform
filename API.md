# API Documentation

## Base URL

```
http://localhost:5000
```

## Endpoints

### Health Check

#### GET /api/health

Check the health status of the API and its services.

**Response:**
```json
{
  "status": "healthy",
  "services": {
    "api": "running",
    "dns_monitor": "active",
    "email_monitor": "active"
  },
  "timestamp": "2025-11-10T12:00:00.000000"
}
```

### DNS Checks

#### GET /api/check/dns/{domain}

Check DNS records for a domain including SPF, DMARC, MX, A, and TXT records.

**Parameters:**
- `domain` (path): The domain name to check (e.g., example.com)

**Example Request:**
```bash
curl http://localhost:5000/api/check/dns/example.com
```

**Response:**
```json
{
  "success": true,
  "domain": "example.com",
  "results": {
    "domain": "example.com",
    "timestamp": "2025-11-10T12:00:00.000000",
    "health_score": 85,
    "checks": {
      "spf": {
        "status": "present",
        "message": "SPF record found and appears valid",
        "record": "v=spf1 include:_spf.example.com ~all",
        "severity": "low"
      },
      "dmarc": {
        "status": "present",
        "message": "DMARC record found with strict policy",
        "record": "v=DMARC1; p=reject; rua=mailto:dmarc@example.com",
        "severity": "low"
      },
      "mx": {
        "status": "present",
        "message": "Found 2 MX record(s)",
        "records": [
          {
            "priority": 10,
            "host": "mail.example.com."
          }
        ],
        "severity": "low"
      }
    }
  },
  "timestamp": "2025-11-10T12:00:00.000000"
}
```

### Email Deliverability Checks

#### GET /api/check/email/{domain}

Check email deliverability including DKIM, blacklist status, reverse DNS, and SMTP connectivity.

**Parameters:**
- `domain` (path): The domain name to check (e.g., example.com)

**Example Request:**
```bash
curl http://localhost:5000/api/check/email/example.com
```

**Response:**
```json
{
  "success": true,
  "domain": "example.com",
  "results": {
    "domain": "example.com",
    "timestamp": "2025-11-10T12:00:00.000000",
    "deliverability_score": 90,
    "checks": {
      "dkim": {
        "status": "present",
        "message": "Found 2 DKIM selector(s)",
        "selectors": [
          {
            "selector": "default",
            "record": "v=DKIM1; k=rsa; p=..."
          }
        ],
        "severity": "low"
      },
      "blacklist": {
        "status": "clean",
        "message": "IP not found on checked blacklists",
        "listings": [],
        "severity": "low"
      },
      "smtp": {
        "status": "reachable",
        "message": "SMTP server mail.example.com is reachable",
        "mx_host": "mail.example.com",
        "severity": "low"
      }
    }
  },
  "timestamp": "2025-11-10T12:00:00.000000"
}
```

### Full Check

#### GET /api/check/full/{domain}

Perform both DNS and email deliverability checks in one request.

**Parameters:**
- `domain` (path): The domain name to check (e.g., example.com)

**Example Request:**
```bash
curl http://localhost:5000/api/check/full/example.com
```

**Response:**
```json
{
  "success": true,
  "domain": "example.com",
  "results": {
    "dns": {
      "health_score": 85,
      "checks": { ... }
    },
    "email": {
      "deliverability_score": 90,
      "checks": { ... }
    }
  },
  "timestamp": "2025-11-10T12:00:00.000000"
}
```

### Domain History

#### GET /api/history/{domain}

Get historical check results for a domain.

**Parameters:**
- `domain` (path): The domain name
- `limit` (query, optional): Number of results to return (default: 10, max: 100)

**Example Request:**
```bash
curl http://localhost:5000/api/history/example.com?limit=5
```

**Response:**
```json
{
  "success": true,
  "domain": "example.com",
  "history": [
    {
      "type": "full",
      "timestamp": "2025-11-10T12:00:00.000000",
      "results": { ... }
    }
  ]
}
```

### List Monitored Domains

#### GET /api/domains

Get a list of all domains currently being monitored.

**Example Request:**
```bash
curl http://localhost:5000/api/domains
```

**Response:**
```json
{
  "success": true,
  "domains": [
    {
      "domain": "example.com",
      "added_at": "2025-11-10T10:00:00.000000",
      "last_check": "2025-11-10T12:00:00.000000",
      "total_checks": 5
    }
  ]
}
```

### Add Domain to Monitoring

#### POST /api/monitor/add

Add a domain to the monitoring list for automated periodic checks.

**Request Body:**
```json
{
  "domain": "example.com"
}
```

**Example Request:**
```bash
curl -X POST http://localhost:5000/api/monitor/add \
  -H "Content-Type: application/json" \
  -d '{"domain":"example.com"}'
```

**Response:**
```json
{
  "success": true,
  "message": "Domain example.com added to monitoring",
  "domain": "example.com"
}
```

### Remove Domain from Monitoring

#### DELETE /api/monitor/remove/{domain}

Remove a domain from the monitoring list.

**Parameters:**
- `domain` (path): The domain name to remove

**Example Request:**
```bash
curl -X DELETE http://localhost:5000/api/monitor/remove/example.com
```

**Response:**
```json
{
  "success": true,
  "message": "Domain example.com removed from monitoring"
}
```

## Status Values

### Check Status
- `present`: Record/service is present and configured
- `missing`: Record/service is not found
- `error`: Error occurred during check
- `clean`: No issues found (blacklist check)
- `listed`: Issues found (blacklist check)
- `reachable`: Service is accessible (SMTP check)
- `unreachable`: Service is not accessible

### Severity Levels
- `low`: No action required, informational
- `medium`: Minor issue that should be addressed
- `high`: Significant issue affecting deliverability
- `critical`: Critical issue requiring immediate attention

## Score Ranges

### Health Score (DNS)
- **90-100**: Excellent DNS configuration
- **75-89**: Good configuration with minor improvements possible
- **60-74**: Acceptable but improvements recommended
- **50-59**: Issues detected that should be addressed
- **0-49**: Critical issues affecting email delivery

### Deliverability Score (Email)
- **90-100**: Excellent deliverability configuration
- **75-89**: Good configuration with minor improvements possible
- **60-74**: Issues detected that may affect deliverability
- **50-59**: Significant issues that should be addressed
- **0-49**: Critical issues likely preventing email delivery

## Error Responses

All endpoints may return error responses in the following format:

```json
{
  "success": false,
  "error": "Error message description"
}
```

**HTTP Status Codes:**
- `200`: Success
- `400`: Bad Request (missing or invalid parameters)
- `500`: Internal Server Error

## Rate Limiting

Currently, there is no rate limiting implemented. For production use, it's recommended to implement rate limiting to prevent abuse.

## CORS

CORS is enabled for all origins. In production, configure CORS to allow only specific origins.

## Examples

### Python

```python
import requests

# Check DNS records
response = requests.get('http://localhost:5000/api/check/dns/example.com')
data = response.json()
print(f"Health Score: {data['results']['health_score']}")

# Add domain to monitoring
response = requests.post(
    'http://localhost:5000/api/monitor/add',
    json={'domain': 'example.com'}
)
print(response.json())
```

### JavaScript

```javascript
// Check DNS records
fetch('http://localhost:5000/api/check/dns/example.com')
  .then(response => response.json())
  .then(data => {
    console.log('Health Score:', data.results.health_score);
  });

// Add domain to monitoring
fetch('http://localhost:5000/api/monitor/add', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
  },
  body: JSON.stringify({ domain: 'example.com' })
})
  .then(response => response.json())
  .then(data => console.log(data));
```

### cURL

```bash
# Full check
curl http://localhost:5000/api/check/full/example.com | jq

# Add to monitoring
curl -X POST http://localhost:5000/api/monitor/add \
  -H "Content-Type: application/json" \
  -d '{"domain":"example.com"}' | jq

# Get history
curl http://localhost:5000/api/history/example.com?limit=5 | jq
```
