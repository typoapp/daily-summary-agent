import logging

from jira import JIRA, JIRAError

from .. import config

logger = logging.getLogger(__name__)


def _get_client() -> JIRA:
    return JIRA(
        server=config.JIRA_SERVER,
        basic_auth=(config.JIRA_EMAIL, config.JIRA_API_TOKEN),
    )


def get_active_tickets() -> list[dict]:
    """Return open tickets assigned to the configured user, ordered by last update."""
    if not config.JIRA_SERVER or not config.JIRA_EMAIL or not config.JIRA_API_TOKEN:
        logger.warning("Jira credentials not configured — skipping ticket fetch.")
        return []

    try:
        client = _get_client()
        jql = (
            f'assignee = "{config.JIRA_USERNAME}" '
            f'AND status NOT IN (Done, Closed, Resolved, Cancelled) '
            f'ORDER BY updated DESC'
        )
        issues = client.search_issues(jql, maxResults=25)

        tickets = []
        for issue in issues:
            tickets.append(
                {
                    "key": issue.key,
                    "summary": issue.fields.summary,
                    "status": issue.fields.status.name,
                    "priority": getattr(issue.fields.priority, "name", "—"),
                    "url": f"{config.JIRA_SERVER}/browse/{issue.key}",
                }
            )

        logger.info("Fetched %d Jira ticket(s).", len(tickets))
        return tickets

    except JIRAError as e:
        logger.error("Jira API error: %s", e.text)
        return []
