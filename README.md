# Daily Summary Agent

Automatically emails you a standup summary before every meeting — what you worked on (from GitHub commits), what's in progress (from Jira), and any blockers. Powered by Gemini.

## How it works

1. Runs in the background, checking your Google Calendar every 5 minutes
2. When a meeting is ~1 hour away, it fetches your recent GitHub commits and active Jira tickets
3. Generates a concise standup summary using Gemini
4. Emails it to you before the meeting starts

---

## Setup

### 1. Prerequisites

- Python 3.11+
- A [Gemini API key](https://aistudio.google.com/app/apikey)
- A [GitHub Personal Access Token](https://github.com/settings/tokens) with `repo` scope
- A Google account with Calendar access
- A Gmail account with [App Passwords](https://myaccount.google.com/apppasswords) enabled (2FA required)
- _(Optional)_ A Jira account

### 2. Clone and install

```bash
git clone https://github.com/naga-a11y/daily-summary-agent.git
cd daily-summary-agent

python3 -m venv env
source env/bin/activate      # Windows: env\Scripts\activate

pip install -r requirements.txt
```

### 3. Configure environment

```bash
cp .env.example .env
```

Open `.env` and fill in:

| Variable | Where to get it |
|---|---|
| `GEMINI_API_KEY` | [aistudio.google.com/app/apikey](https://aistudio.google.com/app/apikey) |
| `GITHUB_TOKEN` | [github.com/settings/tokens](https://github.com/settings/tokens) → Generate new token (classic) → `repo` scope |
| `GITHUB_USERNAME` | Your GitHub handle (e.g. `john-doe`) |
| `SMTP_USERNAME` | Your Gmail address |
| `SMTP_PASSWORD` | Gmail App Password (not your main password) |
| `EMAIL_FROM` | Your Gmail address |
| `EMAIL_TO` | Where to send summaries (can be same as FROM) |

Jira variables are optional — leave them blank to skip ticket fetching.

### 4. Connect Google Calendar

Download OAuth credentials from Google Cloud Console:

1. Go to [console.cloud.google.com](https://console.cloud.google.com)
2. Create a project → **APIs & Services → Enable APIs** → enable **Google Calendar API**
3. **APIs & Services → Credentials → Create Credentials → OAuth 2.0 Client ID**
4. Choose **Desktop App**, download the JSON file
5. Save it as `credentials.json` in the project root

### 5. First run (browser auth)

```bash
python3 main.py
```

On first run, a browser window will open asking you to grant Google Calendar access. After you approve, `token.json` is saved automatically and all future runs are silent.

---

## Running

### Directly

```bash
source env/bin/activate
python3 main.py
```

### With Docker

```bash
# Run once locally first to generate token.json via browser auth (step 5 above)
# Then:
docker compose up -d
docker compose logs -f
```

---

## Configuration

| Variable | Default | Description |
|---|---|---|
| `MEETING_ALERT_MINUTES` | `60` | Send email this many minutes before the meeting |
| `CHECK_INTERVAL_MINUTES` | `5` | How often to poll Google Calendar |

---

## Project structure

```
main.py                        # Entry point
config.py                      # Environment variable loading & validation
src/
  agent.py                     # Gemini summarization
  scheduler.py                 # APScheduler polling loop
  integrations/
    calendar.py                # Google Calendar
    github.py                  # GitHub commits
    jira_client.py             # Jira tickets
    email_sender.py            # SMTP email
```
