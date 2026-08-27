import json
from pathlib import Path
from datetime import datetime
import pytest
from src.data_collector import DataCollector


def test_collect_all_success(github_client, mocker, tmp_path, sample_user_profile, sample_events, sample_repositories, sample_commits, sample_languages):
    """Test successful data collection of all components."""
    # Mock GitHubClient methods
    mocker.patch.object(github_client, "get_user", return_value=sample_user_profile)
    mocker.patch.object(github_client, "get_events", return_value=sample_events)
    mocker.patch.object(github_client, "get_repositories", return_value=sample_repositories)
    
    # We patch get_commits and get_repository_languages to return custom sample payloads
    mocker.patch.object(github_client, "get_commits", return_value=sample_commits)
    mocker.patch.object(github_client, "get_repository_languages", return_value=sample_languages)

    # Initialize DataCollector with temporary path
    collector = DataCollector(client=github_client, output_dir=str(tmp_path))
    results = collector.collect_all()

    # Verify return dictionary structure
    assert results["user"] == sample_user_profile
    assert results["events"] == sample_events
    assert results["repos"] == sample_repositories
    assert len(results["commits"]) == 2  # 2 repositories
    assert results["commits"]["octocat/Hello-World"]["commits"] == sample_commits

    # Verify files were saved correctly
    timestamp = datetime.now().strftime("%Y-%m-%d")
    
    user_file = tmp_path / f"github_user_{timestamp}.json"
    events_file = tmp_path / f"github_events_{timestamp}.json"
    repos_file = tmp_path / f"github_repos_{timestamp}.json"
    commits_file = tmp_path / f"github_commits_{timestamp}.json"

    assert user_file.exists()
    assert events_file.exists()
    assert repos_file.exists()
    assert commits_file.exists()

    with open(user_file, "r", encoding="utf-8") as f:
        saved_user = json.load(f)
        assert saved_user["login"] == "octocat"

    with open(commits_file, "r", encoding="utf-8") as f:
        saved_commits = json.load(f)
        assert "octocat/Hello-World" in saved_commits
        assert "octocat/Spoon-Knife" in saved_commits


def test_collect_all_partial_failure(github_client, mocker, tmp_path, sample_user_profile, sample_events, sample_repositories):
    """Test that data collection completes successfully even if some repository operations fail."""
    # Mock GitHubClient methods
    mocker.patch.object(github_client, "get_user", return_value=sample_user_profile)
    mocker.patch.object(github_client, "get_events", return_value=sample_events)
    mocker.patch.object(github_client, "get_repositories", return_value=sample_repositories)
    
    # Mock get_commits to throw an error for octocat/Spoon-Knife but succeed for octocat/Hello-World
    def mock_get_commits(repo_name, per_page=100):
        if repo_name == "octocat/Spoon-Knife":
            raise Exception("Access Denied or Empty Repo")
        return [{"sha": "mocksha"}]

    mocker.patch.object(github_client, "get_commits", side_effect=mock_get_commits)
    mocker.patch.object(github_client, "get_repository_languages", return_value={"Python": 100})

    collector = DataCollector(client=github_client, output_dir=str(tmp_path))
    results = collector.collect_all()

    # Ensure other collection components are still saved
    assert results["user"] == sample_user_profile
    assert results["events"] == sample_events
    assert results["repos"] == sample_repositories

    # Verify commits were still saved for octocat/Hello-World
    assert "octocat/Hello-World" in results["commits"]
    assert "octocat/Spoon-Knife" in results["commits"]
    assert results["commits"]["octocat/Spoon-Knife"]["commits"] == []
    assert results["commits"]["octocat/Spoon-Knife"]["languages"] == {"Python": 100}

    timestamp = datetime.now().strftime("%Y-%m-%d")
    commits_file = tmp_path / f"github_commits_{timestamp}.json"
    assert commits_file.exists()
