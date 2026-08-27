import logging
import os
from datetime import datetime
from pathlib import Path
from dotenv import load_dotenv

try:
    from .analyzer import ActivityAnalyzer
    from .github_client import GitHubClient
    from .data_collector import DataCollector
    from .logger import setup_logging
except ImportError:
    from analyzer import ActivityAnalyzer
    from github_client import GitHubClient
    from data_collector import DataCollector
    from logger import setup_logging

# Load environment variables
load_dotenv()

# Setup logging (defaults to INFO console logging, DEBUG file logging)
setup_logging()
logger = logging.getLogger("gitpulse.main")


def main() -> None:
    """Run the GitPulse Phase 2 collection and analysis pipeline."""
    username = os.getenv("GITHUB_USERNAME")
    token = os.getenv("GITHUB_TOKEN")

    if not username:
        logger.error("GITHUB_USERNAME environment variable is missing. Please check your .env file.")
        return

    logger.info("=" * 45)
    logger.info("            G I T P U L S E")
    logger.info("     Personal Developer Intelligence")
    logger.info("=" * 45)

    # Initialize GitHub client
    client = GitHubClient(username=username, token=token)

    # Initialize data collector
    collector = DataCollector(client=client)

    # Collect all user data paginated and with cache and retry support
    logger.info("Starting orchestrated data collection...")
    collected = collector.collect_all()

    user_profile = collected.get("user")
    events = collected.get("events") or []

    # Display profile overview
    if user_profile:
        logger.info("-" * 45)
        logger.info(f"GitHub User:         {user_profile.get('login')}")
        logger.info(f"Public Repositories: {user_profile.get('public_repos')}")
        logger.info(f"Followers:           {user_profile.get('followers')}")
        logger.info("-" * 45)
    else:
        logger.warning("User profile was not collected. Skipping profile overview.")

    # Execute analyzer if events were successfully fetched
    if events:
        analyzer = ActivityAnalyzer()

        event_counts = analyzer.count_event_types(events)
        push_events = analyzer.count_push_events(events)
        pull_request_events = analyzer.count_pull_request_events(events)
        issue_events = analyzer.count_issue_events(events)

        logger.info("Recent Activity Summary")
        logger.info("-" * 45)
        logger.info(f"Total Events Fetched:  {len(events)}")
        logger.info(f"Push Events:           {push_events}")
        logger.info(f"Pull Request Events:   {pull_request_events}")
        logger.info(f"Issues Events:         {issue_events}")
        logger.info("-" * 45)

        active_repos = analyzer.extract_active_repositories(events)
        logger.info("Most Active Repositories")
        logger.info("-" * 45)
        if active_repos:
            for repo in active_repos:
                logger.info(f"- {repo}")
        else:
            logger.info("No active repositories identified in recent events.")
        logger.info("-" * 45)

        logger.info("Detailed Event Breakdown")
        logger.info("-" * 45)
        for event_type, count in event_counts.most_common():
            logger.info(f"{event_type:<25} {count}")
        logger.info("-" * 45)
    else:
        logger.warning("No recent events were fetched during this run.")

    logger.info("GitPulse Phase 2 execution run finished successfully.")
    logger.info("=" * 45)


if __name__ == "__main__":
    main()