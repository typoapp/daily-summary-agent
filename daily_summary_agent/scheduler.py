import json
import logging
import os
import signal
import sys
from datetime import datetime, timezone

from apscheduler.schedulers.blocking import BlockingScheduler

from . import config
from .agent import generate_standup_summary
from .integrations.calendar import get_todays_meetings, get_upcoming_meetings
from .integrations.email_sender import send_email
from .integrations.github import get_recent_commits
from .integrations.jira_client import get_active_tickets

logger = logging.getLogger(__name__)

_SENT_FILE = os.path.join(config.CONFIG_DIR, "sent_meetings.json")


def _load_sent() -> dict:
    if os.path.exists(_SENT_FILE):
        try:
            with open(_SENT_FILE, encoding="utf-8") as f:
                return json.load(f)
        except json.JSONDecodeError:
            logger.warning("sent_meetings.json is corrupt — resetting.")
    return {}


def _save_sent(sent: dict) -> None:
    os.makedirs(config.CONFIG_DIR, exist_ok=True)
    with open(_SENT_FILE, "w", encoding="utf-8") as f:
        json.dump(sent, f, indent=2)


def _meeting_display_time(event: dict) -> str:
    start = event.get("start", {})
    dt_str = start.get("dateTime") or start.get("date", "")
    try:
        dt = datetime.fromisoformat(dt_str.replace("Z", "+00:00"))
        return dt.astimezone().strftime("%I:%M %p")
    except ValueError:
        return dt_str


def check_and_send() -> None:
    alert = config.MEETING_ALERT_MINUTES
    slack = config.CHECK_INTERVAL_MINUTES // 2 + 1
    events = get_upcoming_meetings(
        window_start_minutes=alert - slack,
        window_end_minutes=alert + slack,
    )

    if not events:
        logger.debug("No meetings in alert window.")
        return

    sent = _load_sent()
    commits = None
    tickets = None

    for event in events:
        meeting_id = event.get("id")
        if not meeting_id or meeting_id in sent:
            continue

        meeting_name = event.get("summary", "Standup")
        logger.info("Preparing summary for: %s", meeting_name)

        try:
            if commits is None:
                commits = get_recent_commits()
            if tickets is None:
                tickets = get_active_tickets()

            meeting_time = _meeting_display_time(event)
            html_content, plain_content = generate_standup_summary(
                meeting_name=meeting_name,
                meeting_time=meeting_time,
                commits=commits,
                tickets=tickets,
            )

            subject = f"Standup prep: {meeting_name} at {meeting_time}"
            send_email(subject=subject, html_content=html_content, plain_content=plain_content)

            sent[meeting_id] = datetime.now(timezone.utc).isoformat()
            _save_sent(sent)
            logger.info("Summary sent for meeting: %s", meeting_name)

        except Exception:
            logger.exception("Failed to send summary for %s — will retry next cycle.", meeting_name)


def run() -> None:
    config.validate()

    logger.info(
        "Scheduler starting — checking every %d min, alerting %d min before meetings.",
        config.CHECK_INTERVAL_MINUTES,
        config.MEETING_ALERT_MINUTES,
    )

    scheduler = BlockingScheduler(timezone="UTC")

    def _shutdown(signum, _frame):
        logger.info("Received signal %d — shutting down.", signum)
        scheduler.shutdown(wait=False)
        sys.exit(0)

    signal.signal(signal.SIGTERM, _shutdown)
    signal.signal(signal.SIGINT, _shutdown)

    get_todays_meetings()
    check_and_send()

    scheduler.add_job(
        check_and_send,
        "interval",
        minutes=config.CHECK_INTERVAL_MINUTES,
        id="meeting_check",
    )
    scheduler.start()
