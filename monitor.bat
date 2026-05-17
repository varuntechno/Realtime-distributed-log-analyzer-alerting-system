@echo off
REM Monitor Alert Worker logs
REM Run this in another terminal while the system is running

cd /d "%~dp0"

echo.
echo ========================================
echo Monitoring Alert Worker Logs
echo ========================================
echo.

docker compose logs -f alert_worker

pause
