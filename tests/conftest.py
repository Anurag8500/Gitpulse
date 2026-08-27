import pytest
from pathlib import Path
from src.github_client import GitHubClient


@pytest.fixture
def temp_cache_path(tmp_path):
    """Fixture that returns a temporary path for the etags cache file."""
    return tmp_path / "etags_cache.json"


@pytest.fixture
def github_client(temp_cache_path):
    """Fixture that initializes a GitHubClient pointing to a temporary cache file."""
    client = GitHubClient(
        username="octocat",
        token="mock_token",
        cache_path=str(temp_cache_path)
    )
    return client


@pytest.fixture
def sample_user_profile():
    return {
        "login": "octocat",
        "id": 1,
        "public_repos": 2,
        "followers": 20,
    }


@pytest.fixture
def sample_events():
    return [
        {
            "id": "1001",
            "type": "PushEvent",
            "repo": {"name": "octocat/Hello-World"},
            "payload": {"commits": [{"sha": "sha1", "message": "First commit"}]},
        },
        {
            "id": "1002",
            "type": "PullRequestEvent",
            "repo": {"name": "octocat/Hello-World"},
            "payload": {"action": "opened"},
        },
        {
            "id": "1003",
            "type": "IssuesEvent",
            "repo": {"name": "octocat/Spoon-Knife"},
            "payload": {"action": "opened"},
        },
        {
            "id": "1004",
            "type": "PushEvent",
            "repo": {"name": "octocat/Hello-World"},
            "payload": {"commits": [{"sha": "sha2", "message": "Second commit"}]},
        },
    ]


@pytest.fixture
def sample_repositories():
    return [
        {
            "id": 1296269,
            "name": "Hello-World",
            "full_name": "octocat/Hello-World",
            "private": False,
        },
        {
            "id": 1300000,
            "name": "Spoon-Knife",
            "full_name": "octocat/Spoon-Knife",
            "private": False,
        },
    ]


@pytest.fixture
def sample_commits():
    return [
        {
            "sha": "7fd66b83f5c5d27d6e40a0210214a521a021a221",
            "commit": {
                "author": {"name": "The Octocat", "date": "2026-08-25T12:00:00Z"},
                "message": "Update README",
            },
        }
    ]


@pytest.fixture
def sample_languages():
    return {
        "Python": 12534,
        "HTML": 543,
    }
