# Secure Webhook Configuration Guide

## Important Security Notice
Your Slack webhook URL is sensitive data that should NEVER be committed to version control.

## Setup Instructions

### Option 1: Environment Variable (Recommended)
```bash
# Windows
set SLACK_WEBHOOK_URL=YOUR_WEBHOOK_URL_HERE

# Mac/Linux  
export SLACK_WEBHOOK_URL=YOUR_WEBHOOK_URL_HERE

# Then run scripts without passing webhook
python auto_analyze_video.py "video.webm"
```

### Option 2: Pass as Argument
```bash
# Always pass webhook as command-line argument
python auto_analyze_video.py "video.webm" "YOUR_WEBHOOK_URL_HERE"
python analyze_from_url.py "https://loom.com/..." "YOUR_WEBHOOK_URL_HERE"
python analyze_and_notify.py "YOUR_WEBHOOK_URL_HERE" "video.webm"
```

### Option 3: Local Config File (Never Commit)
1. Copy the example config:
   ```bash
   cp config.env.example config.env
   ```

2. Edit `config.env` and add your webhook:
   ```
   SLACK_WEBHOOK_URL=YOUR_WEBHOOK_URL_HERE
   ```

3. Load in your scripts or set as environment variable

## Scripts That Use Webhooks

| Script | Usage |
|--------|-------|
| `auto_analyze_video.py` | `python auto_analyze_video.py video.webm [webhook_url]` |
| `analyze_from_url.py` | `python analyze_from_url.py url [webhook_url]` |
| `analyze_and_notify.py` | `python analyze_and_notify.py webhook_url video.webm` |
| `test_slack_response.py` | `python test_slack_response.py webhook_url` |

## Getting a New Slack Webhook

1. Go to your Slack workspace
2. Navigate to Apps → Incoming Webhooks
3. Add to Slack → Choose channel
4. Copy the webhook URL
5. Keep it secure and never share publicly

## Security Checklist

Before using the scripts:
- [ ] Never hardcode webhook in scripts
- [ ] Never commit webhook to Git
- [ ] Use environment variables or arguments
- [ ] Keep webhook URL private
- [ ] Regenerate if exposed

## Testing Your Webhook

Test that your webhook works:
```bash
python test_slack_response.py "YOUR_WEBHOOK_URL_HERE"
```

This will send a test message to verify connectivity.