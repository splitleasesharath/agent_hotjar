@echo off
REM Send existing UX analysis reports to Slack
REM Usage: send_reports_to_slack.bat YOUR_SLACK_WEBHOOK_URL

if "%1"=="" (
    echo Please provide your Slack webhook URL as an argument
    echo Usage: send_reports_to_slack.bat YOUR_SLACK_WEBHOOK_URL
    exit /b 1
)

echo Sending UX Analysis Reports to Slack...
echo =====================================

python send_to_slack.py %1

echo.
echo Reports sent to Slack!
pause