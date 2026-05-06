import datetime
import logging
import os

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

from .. import config

logger = logging.getLogger(__name__)

SCOPES = ["https://www.googleapis.com/auth/calendar.readonly"]


def _get_credentials() -> Credentials:
    creds = None

    if os.path.exists(config.GOOGLE_TOKEN_FILE):
        creds = Credentials.from_authorized_user_file(config.GOOGLE_TOKEN_FILE, SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not os.path.exists(config.GOOGLE_CREDENTIALS_FILE):
                raise FileNotFoundError(
                    f"Google credentials file not found: {config.GOOGLE_CREDENTIALS_FILE}\n"
                    "Run 'daily-summary-agent setup' to configure."
                )
            flow = InstalledAppFlow.from_client_secrets_file(
                config.GOOGLE_CREDENTIALS_FILE, SCOPES
            )
            creds = flow.run_local_server(port=0)

        os.makedirs(os.path.dirname(config.GOOGLE_TOKEN_FILE), exist_ok=True)
        with open(config.GOOGLE_TOKEN_FILE, "w") as f:
            f.write(creds.to_json())
        logger.info("Google Calendar token saved to %s", config.GOOGLE_TOKEN_FILE)

    return creds


def get_todays_meetings() -> list[dict]:
    """Return all meetings scheduled for today (local time)."""
    service = build("calendar", "v3", credentials=_get_credentials())

    now = datetime.datetime.now(datetime.timezone.utc)
    local_now = now.astimezone()
    start_of_day = local_now.replace(hour=0, minute=0, second=0, microsecond=0)
    end_of_day = local_now.replace(hour=23, minute=59, second=59, microsecond=0)

    result = (
        service.events()
        .list(
            calendarId="primary",
            timeMin=start_of_day.isoformat(),
            timeMax=end_of_day.isoformat(),
            singleEvents=True,
            orderBy="startTime",
        )
        .execute()
    )

    events = result.get("items", [])
    logger.info(
        "Today's meetings (%d): %s",
        len(events),
        ", ".join(e.get("summary", "(no title)") for e in events) or "none",
    )
    return events


def get_upcoming_meetings(window_start_minutes: int, window_end_minutes: int) -> list[dict]:
    """Return meetings whose start time falls between window_start and window_end minutes from now."""
    service = build("calendar", "v3", credentials=_get_credentials())

    now = datetime.datetime.utcnow()
    time_min = (now + datetime.timedelta(minutes=window_start_minutes)).isoformat() + "Z"
    time_max = (now + datetime.timedelta(minutes=window_end_minutes)).isoformat() + "Z"

    result = (
        service.events()
        .list(
            calendarId="primary",
            timeMin=time_min,
            timeMax=time_max,
            singleEvents=True,
            orderBy="startTime",
        )
        .execute()
    )

    events = result.get("items", [])
    logger.info("Found %d meeting(s) in the alert window.", len(events))
    return events
