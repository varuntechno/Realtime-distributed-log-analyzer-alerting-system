#!/usr/bin/env python3
"""
Log Generator Service
Simulates a live web server generating Apache Combined Log Format entries.
"""

import logging
import random
import time
import sys
from datetime import datetime

# Configure logging to file
logging.basicConfig(
    level=logging.INFO,
    format='%(message)s',
    handlers=[
        logging.FileHandler('/tmp/access.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Sample data for realistic log generation
IPS = [
    "192.168.1.100",
    "10.0.0.50",
    "172.16.0.1",
    "203.0.113.45",
    "198.51.100.89",
]

METHODS = ["GET", "POST", "PUT", "DELETE", "PATCH"]

PATHS = [
    "/api/users",
    "/api/products",
    "/api/orders",
    "/health",
    "/login",
    "/logout",
    "/dashboard",
    "/profile",
    "/settings",
    "/not-found",
]

USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36",
    "curl/7.68.0",
    "python-requests/2.28.0",
]


def generate_log_entry() -> str:
    """Generate a single Apache Combined Log Format entry."""
    ip = random.choice(IPS)
    method = random.choice(METHODS)
    path = random.choice(PATHS)
    
    # Weighted status distribution: 70% 200, 10% 404, 10% 301, 10% 500
    status = random.choices(
        [200, 404, 301, 500],
        weights=[70, 10, 10, 10],
        k=1
    )[0]
    
    bytes_sent = random.randint(100, 5000)
    ua = random.choice(USER_AGENTS)
    
    # Apache Combined Log Format
    timestamp = datetime.utcnow().strftime("%d/%b/%Y:%H:%M:%S +0000")
    log_line = f'{ip} - - [{timestamp}] "{method} {path} HTTP/1.1" {status} {bytes_sent} "-" "{ua}"'
    
    return log_line


def main():
    """Main loop: generate log entries and write to file."""
    logger.info("Log generator started. Writing to /tmp/access.log")
    
    try:
        while True:
            log_entry = generate_log_entry()
            logger.info(log_entry)
            
            # Sleep between 0.05 and 0.3 seconds
            time.sleep(random.uniform(0.05, 0.3))
    except KeyboardInterrupt:
        logger.info("Log generator stopped by user")
        sys.exit(0)


if __name__ == "__main__":
    main()
