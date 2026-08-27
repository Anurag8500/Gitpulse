import pytest
from src.analyzer import ActivityAnalyzer


def test_count_event_types(sample_events):
    """Test counting frequency of each event type."""
    analyzer = ActivityAnalyzer()
    counts = analyzer.count_event_types(sample_events)

    assert counts["PushEvent"] == 2
    assert counts["PullRequestEvent"] == 1
    assert counts["IssuesEvent"] == 1
    assert counts["UnknownEvent"] == 0


def test_count_push_events(sample_events):
    """Test counting push events specifically."""
    analyzer = ActivityAnalyzer()
    assert analyzer.count_push_events(sample_events) == 2


def test_count_pull_request_events(sample_events):
    """Test counting PR events specifically."""
    analyzer = ActivityAnalyzer()
    assert analyzer.count_pull_request_events(sample_events) == 1


def test_count_issue_events(sample_events):
    """Test counting issue events specifically."""
    analyzer = ActivityAnalyzer()
    assert analyzer.count_issue_events(sample_events) == 1


def test_extract_active_repositories(sample_events):
    """Test extraction of active repositories ordered by frequency of interaction."""
    analyzer = ActivityAnalyzer()
    repos = analyzer.extract_active_repositories(sample_events)

    # Hello-World has 3 events (2 pushes + 1 PR), Spoon-Knife has 1 event (1 Issue).
    # Hello-World should be first.
    assert len(repos) == 2
    assert repos[0] == "octocat/Hello-World"
    assert repos[1] == "octocat/Spoon-Knife"


def test_analyzer_empty_input():
    """Test analyzer with empty input to ensure it is resilient."""
    analyzer = ActivityAnalyzer()
    empty_list = []

    assert sum(analyzer.count_event_types(empty_list).values()) == 0
    assert analyzer.count_push_events(empty_list) == 0
    assert analyzer.count_pull_request_events(empty_list) == 0
    assert analyzer.count_issue_events(empty_list) == 0
    assert analyzer.extract_active_repositories(empty_list) == []


def test_extract_active_repositories_resilience():
    """Test repository extraction with malformed event missing repo name."""
    analyzer = ActivityAnalyzer()
    malformed_events = [
        {"type": "PushEvent", "repo": {}},  # Empty repo info
        {"type": "IssuesEvent"},            # No repo key at all
        {"type": "PushEvent", "repo": {"name": "octocat/Hello-World"}}
    ]

    repos = analyzer.extract_active_repositories(malformed_events)
    assert repos == ["octocat/Hello-World"]
