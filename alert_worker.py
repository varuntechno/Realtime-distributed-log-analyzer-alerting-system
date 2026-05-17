#!/usr/bin/env python3
"""
Alert Worker Service
Subscribes to Redis channel and sends async HTTP POST to webhook.
"""

import os
import json
import asyncio
import sys
import redis.asyncio
import aiohttp
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Read environment variables
REDIS_HOST = os.getenv("REDIS_HOST", "localhost")
REDIS_PORT = int(os.getenv("REDIS_PORT", 6379))
WEBHOOK_URL = os.getenv("WEBHOOK_URL")

# Validate webhook URL
if not WEBHOOK_URL:
    print("❌ ERROR: WEBHOOK_URL is not set in .env file")
    print("Please configure WEBHOOK_URL in .env before running this service")
    sys.exit(1)


async def send_webhook(session: aiohttp.ClientSession, payload: dict) -> None:
    """
    Send alert payload to Discord webhook via async HTTP POST.
    """
    # Format Discord-compatible message body
    raw_line = payload.get("raw_line", "")
    timestamp = payload.get("timestamp", "")
    
    discord_payload = {
        "content": f"🚨 **500 Internal Server Error**\n```{raw_line}```\n_Detected at {timestamp}_"
    }
    
    try:
        timeout = aiohttp.ClientTimeout(total=10)
        async with session.post(
            WEBHOOK_URL,
            json=discord_payload,
            timeout=timeout
        ) as response:
            if response.status in [200, 204]:
                print("✅ Alert sent successfully!")
            elif response.status >= 400:
                text = await response.text()
                print(f"❌ Webhook returned {response.status}: {text}")
            else:
                print(f"[OK] Alert sent to webhook (status: {response.status})")
    except aiohttp.ClientError as e:
        print(f"❌ Failed to send webhook: {e}")


async def listen(pubsub, session: aiohttp.ClientSession) -> None:
    """
    Async generator loop: listen for messages on Redis channel.
    """
    async for message in pubsub.listen():
        # Skip non-message types
        if message["type"] != "message":
            continue
        
        try:
            # Parse JSON payload
            payload = json.loads(message["data"])
            await send_webhook(session, payload)
        except json.JSONDecodeError as e:
            print(f"[ERROR] Failed to parse message: {e}")


async def main() -> None:
    """
    Main async entry point.
    """
    print(f"👂 Worker listening on Redis at {REDIS_HOST}:{REDIS_PORT}...")
    print(f"🪝 Webhook configured and ready")
    
    # Connect to Redis
    redis_client = redis.asyncio.Redis(
        host=REDIS_HOST,
        port=REDIS_PORT,
        decode_responses=True
    )
    
    try:
        await redis_client.ping()
        print("✅ Connected to Redis")
    except Exception as e:
        print(f"❌ Failed to connect to Redis: {e}")
        await redis_client.close()
        sys.exit(1)
    
    # Subscribe to channel
    pubsub = redis_client.pubsub()
    await pubsub.subscribe("log_alerts")
    print("✅ Alert worker subscribed to 'log_alerts' channel")
    
    # Create HTTP session and listen
    async with aiohttp.ClientSession() as session:
        await listen(pubsub, session)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("Alert worker stopped by user")
        sys.exit(0)
