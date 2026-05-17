#!/usr/bin/env python3
"""
Quick test to verify all modules import correctly.
"""

import sys
import inspect

print("=" * 60)
print("TESTING MODULE IMPORTS")
print("=" * 60)

# Test log_generator
try:
    import log_generator
    print("✓ log_generator imports successfully")
    print(f"  - main() defined: {hasattr(log_generator, 'main')}")
    print(f"  - generate_log_entry() defined: {hasattr(log_generator, 'generate_log_entry')}")
except Exception as e:
    print(f"✗ log_generator import failed: {e}")
    sys.exit(1)

# Test log_analyzer
try:
    import log_analyzer
    print("\n✓ log_analyzer imports successfully")
    print(f"  - tail_log() is generator: {inspect.isgeneratorfunction(log_analyzer.tail_log)}")
    print(f"  - parse_status() defined: {hasattr(log_analyzer, 'parse_status')}")
    print(f"  - STATUS_PATTERN compiled: {hasattr(log_analyzer, 'STATUS_PATTERN')}")
    
    # Test parse_status
    test_line = '192.168.1.1 - - [16/May/2026:10:57:00 +0000] "GET /api/users HTTP/1.1" 500 1234 "-" "curl"'
    status = log_analyzer.parse_status(test_line)
    print(f"  - parse_status() test: extracted status {status} from log line")
    if status != 500:
        print(f"✗ Expected 500, got {status}")
        sys.exit(1)
except Exception as e:
    print(f"✗ log_analyzer import/test failed: {e}")
    sys.exit(1)

# Test alert_worker
try:
    import alert_worker
    print("\n✓ alert_worker imports successfully")
    print(f"  - send_webhook() is async: {inspect.iscoroutinefunction(alert_worker.send_webhook)}")
    print(f"  - listen() is async: {inspect.iscoroutinefunction(alert_worker.listen)}")
    print(f"  - main() is async: {inspect.iscoroutinefunction(alert_worker.main)}")
except Exception as e:
    print(f"✗ alert_worker import failed: {e}")
    sys.exit(1)

print("\n" + "=" * 60)
print("ALL TESTS PASSED ✓")
print("=" * 60)
print("\nSystem is ready to run:")
print("  1. cp .env.example .env")
print("  2. Set WEBHOOK_URL in .env (Discord or Slack)")
print("  3. docker compose up --build")
