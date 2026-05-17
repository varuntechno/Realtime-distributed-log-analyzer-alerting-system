#!/usr/bin/env python3
"""
Log Analyzer Service
Tails /tmp/access.log and publishes HTTP 500 errors to Redis Pub/Sub.
"""

import os
import re
import json
import time
import sys
from datetime import datetime, timezone
import redis
import redis.exceptions
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Read environment variables
REDIS_HOST = os.getenv("REDIS_HOST", "localhost")
REDIS_PORT = int(os.getenv("REDIS_PORT", 6379))

# Compile regex pattern once at module level
STATUS_PATTERN = re.compile(r'"[A-Z]+ .+? HTTP/\d\.\d" (\d{3})')


def tail_log(filepath: str):
    """
    Generator that yields new lines from a file as they appear.
    Seeks to end of file and yields lines as they are appended.
    """
    with open(filepath, 'r') as f:
        # Seek to end of file
        f.seek(0, 2)
        
        while True:
            line = f.readline()
            if line:
                yield line.rstrip('\n')
            else:
                # No new line yet, wait a bit
                time.sleep(0.1)


def parse_status(line: str) -> int | None:
    """
    Extract HTTP status code from a log line.
    Returns int status code or None if not found.
    """
    match = STATUS_PATTERN.search(line)
    if match:
        return int(match.group(1))
    return None


def connect_to_redis(max_retries: int = 3, delay: int = 2) -> redis.Redis:
    """
    Connect to Redis with retry logic.
    Retries up to max_retries times with delay seconds between attempts.
    """
    for attempt in range(max_retries):
        try:
            client = redis.Redis(
                host=REDIS_HOST,
                port=REDIS_PORT,
                decode_responses=True
            )
            # Test the connection
            client.ping()
            print(f"Connected to Redis at {REDIS_HOST}:{REDIS_PORT}")
            return client
        except redis.exceptions.ConnectionError as e:
            if attempt < max_retries - 1:
                print(f"Redis connection failed (attempt {attempt + 1}/{max_retries}). Retrying in {delay}s...")
                time.sleep(delay)
            else:
                print(f"Failed to connect to Redis after {max_retries} attempts")
                raise


def main():
    """Main loop: tail log file and publish 500 errors to Redis."""
    redis_client = connect_to_redis()
    
    print("Log analyzer started. Tailing /tmp/access.log and listening for 500 errors...")
    
    try:
        for line in tail_log('/tmp/access.log'):
            status = parse_status(line)
            
            if status == 500:
                # Create alert payload
                alert = {
                    "timestamp": datetime.now(timezone.utc).isoformat(),
                    "level": "CRITICAL",
                    "status_code": 500,
                    "raw_line": line.strip()
                }
                
                # Serialize to JSON
                payload = json.dumps(alert, ensure_ascii=False)
                
                # Publish to Redis channel
                redis_client.publish("log_alerts", payload)
                print("[ALERT] 500 detected → published to Redis")
    except KeyboardInterrupt:
        print("Log analyzer stopped by user")
        sys.exit(0)
    except redis.exceptions.ConnectionError:
        print("Lost connection to Redis. Exiting.")
        sys.exit(1)


if __name__ == "__main__":
    main()
