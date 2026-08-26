from datetime import datetime
import json
import os
from pathlib import Path

from dotenv import load_dotenv

try:
    from .analyzer import ActivityAnalyzer
    from .github_client import GitHubClient
except ImportError:
    from analyzer import ActivityAnalyzer
    from github_client import GitHubClient


# Load variables from the .env file.
load_dotenv()


# Read configuration.
GITHUB_USERNAME = os.getenv("GITHUB_USERNAME")
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")


def save_json(data: object, file_path: Path) -> None:
    """Save Python data as formatted JSON."""

    file_path.parent.mkdir(parents=True, exist_ok=True)

    with file_path.open("w", encoding="utf-8") as file:
        json.dump(data, file, indent=2)


def main() -> None:
    """Run the GitPulse Phase 0 pipeline."""

    if not GITHUB_USERNAME:
        raise ValueError(
            "GITHUB_USERNAME is missing. Check your .env file."
        )

    print("=" * 40)
    print("            G I T P U L S E")
    print("     Personal Developer Intelligence")
    print("=" * 40)

    client = GitHubClient(
        username=GITHUB_USERNAME,
        token=GITHUB_TOKEN,
    )

    print("\nFetching GitHub profile...")

    user = client.get_user()

    print(f"GitHub User: {user['login']}")
    print(f"Public Repositories: {user['public_repos']}")

    print("\nFetching recent GitHub activity...")

    events = client.get_events()

    date_str = datetime.now().strftime("%Y-%m-%d")
    raw_data_path = Path(f"data/raw/github_events_{date_str}.json")

    save_json(events, raw_data_path)

    analyzer = ActivityAnalyzer()

    event_counts = analyzer.count_event_types(events)

    push_events = analyzer.count_push_events(events)
    pull_request_events = analyzer.count_pull_request_events(events)
    issue_events = analyzer.count_issue_events(events)

    print("\nRecent Activity")
    print("-" * 40)
    print(f"Total Events:        {len(events)}")
    print(f"Push Events:         {push_events}")
    print(f"Pull Requests:       {pull_request_events}")
    print(f"Issues:              {issue_events}")

    active_repos = analyzer.extract_active_repositories(events)
    print("\nActive Repositories")
    print("-" * 40)
    if active_repos:
        for repo in active_repos:
            print(f"- {repo}")
    else:
        print("No active repositories found in recent events.")

    print("\nAll Event Types")
    print("-" * 40)

    for event_type, count in event_counts.most_common():
        print(f"{event_type:<25} {count}")

    print(f"\nRaw data saved to: {raw_data_path}")

    print("\nData collection successful.")
    print("=" * 40)


if __name__ == "__main__":
    main()