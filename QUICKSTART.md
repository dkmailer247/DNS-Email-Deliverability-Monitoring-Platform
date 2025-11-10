# Quick Setup Guide

## Prerequisites
- Python 3.9+ OR Docker

## Option 1: Quick Start with Python

### 1. Clone and Install
```bash
git clone https://github.com/dkmailer247/DNS-Email-Deliverability-Monitoring-Platform.git
cd DNS-Email-Deliverability-Monitoring-Platform
pip install -r requirements.txt
```

### 2. Run the Application
```bash
python app.py
```

Access the dashboard at: http://localhost:5000

### 3. (Optional) Run the Scheduler
In a separate terminal:
```bash
python scheduler.py
```

## Option 2: Quick Start with Docker

### 1. Clone and Start
```bash
git clone https://github.com/dkmailer247/DNS-Email-Deliverability-Monitoring-Platform.git
cd DNS-Email-Deliverability-Monitoring-Platform
docker-compose up -d
```

Access the dashboard at: http://localhost:5000

### 2. View Logs
```bash
docker-compose logs -f
```

### 3. Stop
```bash
docker-compose down
```

## Usage Examples

### Web Dashboard
1. Open http://localhost:5000 in your browser
2. Enter a domain name (e.g., `google.com`)
3. Click one of the check buttons:
   - **Check DNS Records** - Verify SPF, DMARC, MX, A, TXT records
   - **Check Email Deliverability** - Check DKIM, blacklist, SMTP
   - **Full Check** - Run all checks

### API Examples

**Check DNS:**
```bash
curl http://localhost:5000/api/check/dns/example.com
```

**Check Email Deliverability:**
```bash
curl http://localhost:5000/api/check/email/example.com
```

**Full Check:**
```bash
curl http://localhost:5000/api/check/full/example.com
```

**Add to Monitoring:**
```bash
curl -X POST http://localhost:5000/api/monitor/add \
  -H "Content-Type: application/json" \
  -d '{"domain":"example.com"}'
```

**Get History:**
```bash
curl http://localhost:5000/api/history/example.com?limit=5
```

## Configuration

Copy `.env.example` to `.env` and customize:

```bash
cp .env.example .env
```

Edit `.env`:
```
FLASK_ENV=development  # Use 'production' in production
PORT=5000
SECRET_KEY=your-secret-key-here
```

## Troubleshooting

### Port Already in Use
If port 5000 is already in use, change it in `.env`:
```
PORT=8080
```

### DNS Resolution Issues
Some networks block port 53 (DNS). Try using a different network or VPN.

### SMTP Connection Timeouts
Some networks block port 25 (SMTP). The platform will still work but SMTP checks may fail.

## What's Next?

1. **Add domains to monitoring**: Use the API or dashboard to add domains
2. **View results**: Check the dashboard for health scores and issues
3. **Set up scheduler**: Run `scheduler.py` for automated checks every 6 hours
4. **Review API docs**: See `API.md` for complete API documentation
5. **Deploy**: Use Docker Compose for production deployment

## Need Help?

- Read the full documentation: `README.md`
- API documentation: `API.md`
- Check logs for errors
- Open an issue on GitHub

## Security Notes

- Change `SECRET_KEY` in production
- Run with `FLASK_ENV=production` in production
- Consider adding rate limiting for public APIs
- Restrict CORS origins in production
