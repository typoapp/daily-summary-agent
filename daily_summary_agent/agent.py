import logging

from google import genai

from . import config

logger = logging.getLogger(__name__)

_client = genai.Client(api_key=config.GEMINI_API_KEY)


def generate_standup_summary(
    meeting_name: str,
    meeting_time: str,
    commits: list[dict],
    tickets: list[dict],
) -> tuple[str, str]:
    """
    Generate a standup-ready summary using Gemini.
    Returns (html_content, plain_text_content).
    """
    commits_block = (
        "\n".join(
            f"  - [{c['sha']}] {c['repo']}: {c['message']}"
            for c in commits
        )
        if commits
        else "  (no commits found since yesterday)"
    )

    tickets_block = (
        "\n".join(
            f"  - {t['key']} [{t['status']}] ({t['priority']}): {t['summary']}"
            for t in tickets
        )
        if tickets
        else "  (no active Jira tickets found)"
    )

    prompt = f"""You are helping a software engineer prepare for their standup meeting.

Meeting: {meeting_name}
Starting at: {meeting_time}

--- GitHub commits (since yesterday midnight) ---
{commits_block}

--- Active Jira tickets ---
{tickets_block}

Write a concise standup summary the engineer can read aloud or copy-paste into Slack.
Structure it with exactly three sections:
1. **What I did** — summarize the commits in plain language, grouped by theme if possible
2. **What I'm working on next** — based on in-progress Jira tickets
3. **Blockers** — flag anything that looks stuck or needs attention; write "None" if there are no obvious blockers

Rules:
- Keep each section to 2-4 bullet points max
- Use past tense for "What I did", present/future tense for the rest
- Do not include ticket keys or commit SHAs in the spoken summary — keep it human

Respond with two versions separated by the exact delimiter "---PLAINTEXT---":
1. First: an HTML version using only <h3>, <ul>, <li>, <strong>, <a> tags (no <html>/<body> wrapper)
2. Second: a plain-text version

HTML version first, then the delimiter, then plain text."""

    response = _client.models.generate_content(
        model="gemini-2.5-pro",
        contents=prompt,
    )

    full_text = response.text or ""

    if "---PLAINTEXT---" in full_text:
        html_part, plain_part = full_text.split("---PLAINTEXT---", 1)
        return html_part.strip(), plain_part.strip()

    return full_text.strip(), ""
