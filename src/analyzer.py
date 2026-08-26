from collections import Counter


class ActivityAnalyzer:
    """Analyze GitHub events and produce simple statistics."""

    def count_event_types(self, events: list) -> Counter:
        """Count how many times each GitHub event type appears."""

        event_types = [event.get("type", "UnknownEvent") for event in events]

        return Counter(event_types)

    def count_push_events(self, events: list) -> int:
        """Count PushEvent objects."""

        return sum(
            1
            for event in events
            if event.get("type") == "PushEvent"
        )

    def count_pull_request_events(self, events: list) -> int:
        """Count PullRequestEvent objects."""

        return sum(
            1
            for event in events
            if event.get("type") == "PullRequestEvent"
        )

    def count_issue_events(self, events: list) -> int:
        """Count IssuesEvent objects."""

        return sum(
            1
            for event in events
            if event.get("type") == "IssuesEvent"
        )

    def extract_active_repositories(self, events: list) -> list[str]:
        """Extract unique repository names from events, ordered by activity frequency."""

        repos = [
            event.get("repo", {}).get("name")
            for event in events
            if event.get("repo")
        ]
        # Filter out None/empty values
        repos = [r for r in repos if r]
        
        return [repo for repo, _ in Counter(repos).most_common()]