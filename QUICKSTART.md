# Quick Start Guide - Windows

## Prerequisites
- Docker Desktop installed and running
- Docker Compose v2+

## Step 1: Configure Webhook (One-time)

Edit `.env` file in this directory and replace:
```
WEBHOOK_URL=https://discord.com/api/webhooks/YOUR_ID/YOUR_TOKEN
```

With your actual Discord or Slack webhook URL:

**For Discord:**
1. Open Discord server
2. Go to Server Settings → Integrations → Webhooks
3. Create New Webhook
4. Copy the webhook URL
5. Paste into `.env` as `WEBHOOK_URL=<your-url>`

**For Slack:**
1. Go to https://api.slack.com/apps
2. Create New App → From scratch
3. Activate Incoming Webhooks
4. Create New Webhook to Workspace
5. Copy webhook URL to `.env`

## Step 2: Start the System

**Option A: Using Batch File (Easiest)**
```bash
Double-click: start.bat
```

**Option B: Using Command Line**
```bash
cd "C:\Users\shiva\OneDrive\Documents\realtime distributed log analyzer& alerting system"
docker compose up --build
```

## Step 3: Monitor Alerts (in another terminal)

**Option A: Using Batch File**
```bash
Double-click: monitor.bat
```

**Option B: Using Command Line**
```bash
cd "C:\Users\shiva\OneDrive\Documents\realtime distributed log analyzer& alerting system"
docker compose logs -f alert_worker
```

## What to Expect

**Build Phase (1-3 minutes):**
```
[+] Building 2.3s (13/13) FINISHED
[+] Running 4/4
  ✓ Container redis    Started
  ✓ Container log_generator    Started
  ✓ Container log_analyzer    Started
  ✓ Container alert_worker    Started
```

**Log Generator Output:**
```
log_generator_1  | INFO:root:Log generator started. Writing to /tmp/access.log
log_generator_1  | 192.168.1.100 - - [16/May/2026:11:06:24 +0000] "GET /api/users HTTP/1.1" 200 1234 "-" "curl"
```

**Log Analyzer Output (when 500 detected):**
```
log_analyzer_1  | Connected to Redis at redis:6379
log_analyzer_1  | [ALERT] 500 detected → published to Redis
```

**Alert Worker Output (when webhook fires):**
```
alert_worker_1  | Connected to Redis at redis:6379
alert_worker_1  | Alert worker subscribed to 'log_alerts' channel
alert_worker_1  | [OK] Alert sent to webhook (status: 204)
```

**Discord/Slack Webhook Receives:**
```
🚨 **500 Internal Server Error**
192.168.1.100 - - [16/May/2026:11:06:50 +0000] "POST /api/orders HTTP/1.1" 500 542 "-" "python-requests"
_Detected at 2026-05-16T11:06:50.123456+00:00_
```

## Stopping the System

Press `Ctrl+C` in the terminal running `docker compose up`

Or use:
```bash
docker compose down
```

## Troubleshooting

### "No docker command found"
- Docker Desktop is not installed or not running
- Install from: https://www.docker.com/products/docker-desktop

### "Connection refused" errors
- Wait 15-20 seconds for Redis to start
- Check: `docker compose ps`

### "No alerts appearing"
- This is normal! 10% of logs randomly generate 500 errors
- Wait 30+ seconds for hundreds of logs
- Check logs: `docker compose logs log_generator`

### Webhook not receiving messages
- Verify WEBHOOK_URL is correct in .env
- Check alert_worker logs: `docker compose logs alert_worker`
- Test webhook with curl

## Useful Commands

**View all services:**
```bash
docker compose ps
```

**View specific service logs:**
```bash
docker compose logs redis
docker compose logs log_generator
docker compose logs log_analyzer
docker compose logs alert_worker
```

**Stop all services:**
```bash
docker compose down
```

**Remove all containers and volumes:**
```bash
docker compose down -v
```

**View Redis pubsub activity:**
```bash
docker compose exec redis redis-cli PUBSUB CHANNELS
```

**Manually trigger a 500 error alert (for testing):**
```bash
docker compose exec log_analyzer bash -c 'echo "192.168.1.1 - - [$(date +'%d/%b/%Y:%H:%M:%S +0000')] \"GET /test HTTP/1.1\" 500 100 \"-\" \"test\"" >> /tmp/access.log'
```

---

**Next Step:** Edit `.env` with your webhook URL, then run `start.bat`
