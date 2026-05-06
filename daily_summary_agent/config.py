import os
import sys
from pathlib import Path

from dotenv import load_dotenv

CONFIG_DIR = Path.home() / ".daily-summary-agent"
CONFIG_FILE = CONFIG_DIR / "config.env"

# Load from ~/.daily-summary-agent/config.env (installed) or .env (local dev)
load_dotenv(CONFIG_FILE)
load_dotenv()

# Google Calendar
GOOGLE_CREDENTIALS_FILE = os.getenv("GOOGLE_CREDENTIALS_FILE", str(CONFIG_DIR / "credentials.json"))
GOOGLE_TOKEN_FILE = os.getenv("GOOGLE_TOKEN_FILE", str(CONFIG_DIR / "token.json"))

# GitHub
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")
GITHUB_USERNAME = os.getenv("GITHUB_USERNAME")

# Jira (optional)
JIRA_SERVER = os.getenv("JIRA_SERVER")
JIRA_EMAIL = os.getenv("JIRA_EMAIL")
JIRA_API_TOKEN = os.getenv("JIRA_API_TOKEN")
JIRA_USERNAME = os.getenv("JIRA_USERNAME")

# Email
SMTP_HOST = os.getenv("SMTP_HOST", "smtp.gmail.com")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
SMTP_USERNAME = os.getenv("SMTP_USERNAME")
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD")
EMAIL_FROM = os.getenv("EMAIL_FROM")
EMAIL_TO = os.getenv("EMAIL_TO")

# Gemini
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

# Scheduler
CHECK_INTERVAL_MINUTES = int(os.getenv("CHECK_INTERVAL_MINUTES", "5"))
MEETING_ALERT_MINUTES = int(os.getenv("MEETING_ALERT_MINUTES", "60"))

_REQUIRED = {
    "GEMINI_API_KEY": GEMINI_API_KEY,
    "GITHUB_TOKEN": GITHUB_TOKEN,
    "GITHUB_USERNAME": GITHUB_USERNAME,
    "SMTP_USERNAME": SMTP_USERNAME,
    "SMTP_PASSWORD": SMTP_PASSWORD,
    "EMAIL_FROM": EMAIL_FROM,
    "EMAIL_TO": EMAIL_TO,
}


def validate() -> None:
    missing = [k for k, v in _REQUIRED.items() if not v]
    if missing:
        print(f"ERROR: Missing required config: {', '.join(missing)}", file=sys.stderr)
        print(f"Run 'daily-summary-agent setup' to configure.", file=sys.stderr)
        sys.exit(1)
