@echo off
REM Start Real-Time Distributed Log Analyzer & Alerting System
REM This script builds and starts all Docker containers

echo.
echo ========================================
echo Starting Log Analyzer System
echo ========================================
echo.

REM Navigate to project directory
cd /d "%~dp0"

REM Check if .env exists
if not exist .env (
    echo Creating .env from template...
    copy .env.example .env
    echo.
    echo ✓ .env created
    echo.
    echo IMPORTANT: Edit .env and replace WEBHOOK_URL with your actual Discord/Slack webhook
    echo Then run this script again.
    echo.
    pause
    exit /b 1
)

echo Configuration (.env):
type .env
echo.

REM Build and start containers
echo Building Docker images and starting services...
echo.
docker compose up --build

pause
