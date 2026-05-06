import datetime
import itertools
import logging

import github
from github import Github, GithubException

from .. import config

logger = logging.getLogger(__name__)


def get_recent_commits() -> list[dict]:
    """
    Return commits pushed by the configured user from yesterday midnight (local time) until now.
    Checks all branches so feature-branch / PR commits are included.
    """
    if not config.GITHUB_TOKEN or not config.GITHUB_USERNAME:
        logger.warning("GitHub credentials not configured — skipping commit fetch.")
        return []

    g = Github(auth=github.Auth.Token(config.GITHUB_TOKEN))

    local_now = datetime.datetime.now().astimezone()
    yesterday_midnight = (local_now - datetime.timedelta(days=1)).replace(
        hour=0, minute=0, second=0, microsecond=0
    )
    since = yesterday_midnight.astimezone(datetime.timezone.utc)

    pushed_repos = set()
    try:
        user = g.get_user(config.GITHUB_USERNAME)
        for event in user.get_events():
            event_time = event.created_at.replace(tzinfo=datetime.timezone.utc)
            if event_time < since:
                break
            if event.type == "PushEvent":
                pushed_repos.add(event.repo.name)
    except GithubException as e:
        logger.error("GitHub Events API error: %s", e)
        return []

    seen_shas = set()
    commits = []
    for repo_name in pushed_repos:
        try:
            repo = g.get_repo(repo_name)
            for branch in repo.get_branches():
                for commit in itertools.islice(
                    repo.get_commits(sha=branch.name, author=config.GITHUB_USERNAME, since=since),
                    50,
                ):
                    if commit.sha in seen_shas:
                        continue
                    seen_shas.add(commit.sha)
                    commits.append(
                        {
                            "repo": repo_name,
                            "sha": commit.sha[:7],
                            "message": commit.commit.message.split("\n")[0],
                            "url": commit.html_url,
                            "timestamp": commit.commit.author.date.isoformat(),
                        }
                    )
        except GithubException as e:
            logger.warning("Could not fetch commits for %s: %s", repo_name, e)

    logger.info(
        "Fetched %d commit(s) from GitHub (since %s).",
        len(commits),
        yesterday_midnight.strftime("%Y-%m-%d %H:%M %Z"),
    )
    return commits
