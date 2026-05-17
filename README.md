# Real-Time Distributed Log Analyzer & Alerting System

A production-ready system that generates realistic server logs, analyzes them in real-time, detects HTTP 500 errors, and sends instant alerts to Discord or Slack via webhooks.

## Architecture

```
                     ┌─────────────────┐
                     │   Log Generator │ (sync)
                     └────────┬────────┘
                              │
                        /tmp/access.log
                              │
                     ┌────────▼────────┐
                     │  Log Analyzer   │ (sync + Redis Pub)
                     └────────┬────────┘
                              │
                        Redis Channel
                        "log_alerts"
                              │
                     ┌────────▼────────┐
                     │  Alert Worker   │ (async + webhook)
                     └─────────────────┘
                              │
                        ▼ Discord/Slack
```

**Data Flow:**
1. Log Generator writes Apache Combined Log Format entries to `/tmp/access.log` every 0.05–0.3 seconds
2. Log Analyzer tails the log file using a generator, detects HTTP 500 errors, and publishes structured alerts to Redis channel `log_alerts`
3. Alert Worker subscribes to `log_alerts`, receives alerts asynchronously, and sends formatted messages to a Discord/Slack webhook

## Prerequisites

- Docker v24+
- Docker Compose v2+

## Setup

### 1. Clone or navigate to the project directory
```bash
cd log-analyzer
```

### 2. Create `.env` from template
```bash
cp .env.example .env
```

### 3. Configure your webhook
Edit `.env` and replace the `WEBHOOK_URL` with your Discord or Slack webhook URL:

**Discord Example:**
```
WEBHOOK_URL=https://discord.com/api/webhooks/1234567890/abcdefghijklmnop
```

**Slack Example:**
```
WEBHOOK_URL=https://hooks.slack.com/services/YOUR/WEBHOOK/URL
```

## Running the System

### Start all services
```bash
docker compose up --build
```

This command:
- Builds the Docker image
- Starts Redis (broker)
- Starts Log Generator (writes logs)
- Starts Log Analyzer (reads logs, detects 500s)
- Starts Alert Worker (subscribes, sends webhooks)

### View logs
```bash
docker compose logs -f alert_worker
```

### Stop the system
```bash
docker compose down
```

## How It Works

1. **Log Generator** continuously writes realistic Apache combined log entries with a weighted status distribution (70% 200, 10% 404, 10% 301, 10% 500) to `/tmp/access.log`

2. **Log Analyzer** opens `/tmp/access.log` and uses a Python generator to tail new lines without loading the file into memory. When it detects a line with HTTP status code 500, it parses the line and publishes a structured JSON alert to Redis channel `log_alerts`

3. **Alert Worker** subscribes to the Redis channel asynchronously using `redis.asyncio`, receives each alert, formats it as a Discord/Slack message, and sends it via HTTP POST to your webhook with a 10-second timeout

All services run inside Docker containers and communicate only via Redis Pub/Sub, enabling horizontal scaling.

## Extending the System

### Add a new alert rule

Edit `log_analyzer.py` to detect additional HTTP status codes:

```python
if status in [500, 502, 503]:  # Add 502, 503
    alert = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "level": "CRITICAL" if status == 500 else "WARNING",
        "status_code": status,
        "raw_line": line.strip()
    }
    redis_client.publish("log_alerts", json.dumps(alert))
```

### Add a new subscriber service

Create a new Python file (e.g., `metrics_worker.py`) that:
1. Connects to Redis using `redis.asyncio.Redis()`
2. Subscribes to `log_alerts` channel
3. Parses alerts and stores metrics in a database or sends to monitoring platform

### Scale horizontally

Run multiple instances of `alert_worker`:
```bash
docker compose up --scale alert_worker=3
```

Each worker independently pulls messages from the Redis channel, allowing horizontal scaling of alert processing.

## Production Checklist

- [ ] Set `WEBHOOK_URL` in `.env` (never hardcode it)
- [ ] Replace Discord webhook with your actual webhook
- [ ] Monitor `docker compose logs` for errors during startup
- [ ] Test alert delivery by manually injecting a 500 error
- [ ] Set resource limits in `docker-compose.yml` for production
- [ ] Enable Docker log rotation to prevent disk overflow
- [ ] Use a managed Redis service (AWS ElastiCache, Azure Cache for Redis) instead of containerized Redis in production
