# ⚠️ CRITICAL SECURITY WARNING ⚠️

## NEVER COMMIT WEBHOOK URLs OR API KEYS TO VERSION CONTROL

### Your Slack Webhook URL is SENSITIVE DATA
The webhook URL (`https://hooks.slack.com/services/...`) is a SECRET that allows anyone who has it to post messages to your Slack channel. 

**NEVER:**
- ❌ Hardcode webhook URLs in Python scripts that get committed
- ❌ Save webhook URLs in configuration files that get pushed to Git
- ❌ Include webhook URLs in documentation or README files
- ❌ Share webhook URLs in public forums or issues

**ALWAYS:**
- ✅ Pass webhook URLs as command-line arguments
- ✅ Use environment variables for storing secrets
- ✅ Keep webhook URLs in `.gitignore`'d files only
- ✅ Regenerate webhooks if they get exposed

### How to Use Scripts Safely

```bash
# SAFE - Pass as argument (never save in script)
python send_to_slack.py "YOUR_WEBHOOK_URL"

# SAFE - Use environment variable
export SLACK_WEBHOOK="YOUR_WEBHOOK_URL"
python send_to_slack.py $SLACK_WEBHOOK
```

### If You Accidentally Expose a Webhook

1. **Immediately** go to Slack and revoke the webhook
2. Generate a new webhook URL
3. Remove the exposed webhook from Git history:
   ```bash
   git filter-branch --force --index-filter \
     "git rm --cached --ignore-unmatch PATH_TO_FILE" \
     --prune-empty --tag-name-filter cat -- --all
   ```
4. Force push to overwrite history
5. Notify your team about the security incident

### Safe Configuration Methods

#### Option 1: Environment Variable (Recommended)
```python
import os
webhook_url = os.environ.get('SLACK_WEBHOOK_URL')
if not webhook_url:
    print("Please set SLACK_WEBHOOK_URL environment variable")
    sys.exit(1)
```

#### Option 2: Local Config File (Never Commit)
Create `config.env` (add to .gitignore):
```
SLACK_WEBHOOK=https://hooks.slack.com/services/...
```

Load in Python:
```python
from dotenv import load_dotenv
load_dotenv('config.env')
webhook_url = os.getenv('SLACK_WEBHOOK')
```

#### Option 3: Command Line Argument (Current Method)
```python
webhook_url = sys.argv[1]  # Pass as argument, never hardcode
```

### Files to NEVER Commit

- Any file containing the actual webhook URL
- Modified versions of `send_to_slack.py` with hardcoded URLs
- Configuration files with secrets
- Shell scripts with embedded webhooks
- Documentation with real webhook URLs

### Security Checklist

Before committing:
- [ ] Check no files contain the webhook URL
- [ ] Verify `.gitignore` includes sensitive files
- [ ] Review all Python files for hardcoded secrets
- [ ] Ensure webhook URL is not in any comments
- [ ] Confirm no backup files (.bak, ~) contain secrets

### Remember

**A leaked webhook URL = Anyone can spam your Slack**

When in doubt, regenerate your webhook and update your local configuration.

---

This repository's `.gitignore` is configured to exclude sensitive files.
Always verify before pushing to any repository.