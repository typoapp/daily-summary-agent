import getpass
import logging
import os
import shutil
import sys
from pathlib import Path

CONFIG_DIR = Path.home() / ".daily-summary-agent"
CONFIG_FILE = CONFIG_DIR / "config.env"
CREDS_FILE = CONFIG_DIR / "credentials.json"


def _write_config(values: dict) -> None:
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    lines = [f"{k}={v}" for k, v in values.items() if v]
    CONFIG_FILE.write_text("\n".join(lines) + "\n")
    CONFIG_FILE.chmod(0o600)


def setup() -> None:
    print("Daily Summary Agent — Setup\n")

    values = {}

    # Gemini
    print("1. Gemini API key")
    print("   Get it at: https://aistudio.google.com/app/apikey")
    values["GEMINI_API_KEY"] = getpass.getpass("   API key: ").strip()

    # GitHub
    print("\n2. GitHub")
    print("   Get a token at: https://github.com/settings/tokens → repo scope")
    values["GITHUB_TOKEN"] = getpass.getpass("   Personal Access Token: ").strip()
    values["GITHUB_USERNAME"] = input("   Username: ").strip()

    # Email
    print("\n3. Gmail")
    print("   Generate an App Password at: https://myaccount.google.com/apppasswords")
    email = input("   Gmail address: ").strip()
    values["SMTP_USERNAME"] = email
    values["EMAIL_FROM"] = email
    values["EMAIL_TO"] = email
    values["SMTP_PASSWORD"] = getpass.getpass("   App Password: ").strip()

    # Jira (optional)
    print("\n4. Jira (optional — press Enter to skip)")
    jira_server = input("   Server URL (e.g. https://company.atlassian.net): ").strip()
    if jira_server:
        values["JIRA_SERVER"] = jira_server
        values["JIRA_EMAIL"] = input("   Email: ").strip()
        values["JIRA_API_TOKEN"] = getpass.getpass("   API token: ").strip()
        values["JIRA_USERNAME"] = input("   Username: ").strip()

    # Google Calendar credentials.json
    print("\n5. Google Calendar credentials")
    print("   Download from: https://console.cloud.google.com")
    print("   APIs & Services → Credentials → OAuth 2.0 Client ID → Desktop App → Download JSON")
    creds_path = input("   Path to downloaded credentials.json: ").strip()
    creds_path = Path(creds_path).expanduser()
    if creds_path.exists():
        shutil.copy(creds_path, CREDS_FILE)
        values["GOOGLE_CREDENTIALS_FILE"] = str(CREDS_FILE)
        values["GOOGLE_TOKEN_FILE"] = str(CONFIG_DIR / "token.json")
        print(f"   Copied to {CREDS_FILE}")
    else:
        print(f"   File not found — copy it manually to {CREDS_FILE} before starting.")

    _write_config(values)
    print(f"\nConfig saved to {CONFIG_FILE}")
    print("\nRun 'daily-summary-agent start' to launch.")
    print("A browser window will open on first run for Google Calendar access.\n")


def start() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        handlers=[logging.StreamHandler(sys.stdout)],
    )

    if not CONFIG_FILE.exists():
        print("No configuration found. Run 'daily-summary-agent setup' first.")
        sys.exit(1)

    from daily_summary_agent.scheduler import run
    run()


def main() -> None:
    command = sys.argv[1] if len(sys.argv) > 1 else None

    if command == "setup":
        setup()
    elif command == "start":
        start()
    else:
        print("Usage:")
        print("  daily-summary-agent setup   — first-time configuration wizard")
        print("  daily-summary-agent start   — start the agent")
