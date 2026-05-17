#!/bin/bash
# Quick test script to verify the system

echo "================================"
echo "Testing Log Analyzer System"
echo "================================"

cd "$(dirname "$0")"

# Create .env if it doesn't exist
if [ ! -f .env ]; then
    echo "Creating .env from template..."
    cp .env.example .env
    echo "✓ .env created"
fi

# Show configuration
echo ""
echo "Configuration (.env):"
grep -E "^[A-Z_]+" .env | sed 's/^/  /'

echo ""
echo "Docker images available:"
docker images | grep -E "redis|python" || echo "  (will be pulled during docker compose up)"

echo ""
echo "================================"
echo "SYSTEM STATUS: Ready to test"
echo "================================"
echo ""
echo "Next steps:"
echo "  1. Edit .env and set WEBHOOK_URL to your Discord/Slack webhook"
echo "  2. Run: docker compose up --build"
echo "  3. Monitor: docker compose logs -f alert_worker"
echo ""
echo "To test alerts:"
echo "  docker compose exec log_analyzer bash -c 'echo \"192.168.1.1 - - [\\$(date)] \\\"GET /test HTTP/1.1\\\" 500 100 \\\"-\\\" \\\"test\\\"\" >> /tmp/access.log'"
