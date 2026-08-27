import time
import pytest
import requests
import responses
from src.github_client import GitHubClient


@responses.activate
def test_get_user_success(github_client, sample_user_profile):
    """Test successful user retrieval."""
    url = f"{github_client.BASE_URL}/users/{github_client.username}"
    responses.add(
        responses.GET,
        url,
        json=sample_user_profile,
        status=200
    )

    data = github_client.get_user()
    assert data["login"] == "octocat"
    assert data["public_repos"] == 2
    assert len(responses.calls) == 1


@responses.activate
def test_get_events_paginated(github_client):
    """Test paginated events retrieval follows the Link header."""
    url1 = f"{github_client.BASE_URL}/users/{github_client.username}/events"
    url2 = f"{github_client.BASE_URL}/users/{github_client.username}/events?page=2"

    responses.add(
        responses.GET,
        url1,
        json=[{"id": "1"}, {"id": "2"}],
        status=200,
        headers={"Link": f'<{url2}>; rel="next"'}
    )
    responses.add(
        responses.GET,
        url2,
        json=[{"id": "3"}],
        status=200
    )

    events = github_client.get_events()
    assert len(events) == 3
    assert [e["id"] for e in events] == ["1", "2", "3"]
    assert len(responses.calls) == 2


@responses.activate
def test_rate_limit_handling(github_client, mocker, sample_user_profile):
    """Test that the client sleeps when X-RateLimit-Remaining is 0."""
    url = f"{github_client.BASE_URL}/users/{github_client.username}"
    mock_sleep = mocker.patch("time.sleep")
    mock_time = mocker.patch("time.time", return_value=1000)

    # First call: Rate limit exhausted, Reset at 1010 (sleep 10 + 1 = 11 seconds)
    responses.add(
        responses.GET,
        url,
        json={"message": "API rate limit exceeded"},
        status=403,
        headers={"X-RateLimit-Remaining": "0", "X-RateLimit-Reset": "1010"}
    )
    # Second call (after sleep & retry): Success
    responses.add(
        responses.GET,
        url,
        json=sample_user_profile,
        status=200,
        headers={"X-RateLimit-Remaining": "4999"}
    )

    data = github_client.get_user()
    assert data["login"] == "octocat"
    assert mock_sleep.call_count == 1
    mock_sleep.assert_called_with(11)  # 1010 - 1000 + 1
    assert len(responses.calls) == 2


@responses.activate
def test_retry_on_server_error(github_client, mocker, sample_user_profile):
    """Test that the client retries with exponential backoff on 5xx errors."""
    url = f"{github_client.BASE_URL}/users/{github_client.username}"
    mock_sleep = mocker.patch("time.sleep")

    # Fail twice with 502, then succeed
    responses.add(responses.GET, url, status=502)
    responses.add(responses.GET, url, status=502)
    responses.add(responses.GET, url, json=sample_user_profile, status=200)

    data = github_client.get_user()
    assert data["login"] == "octocat"
    assert mock_sleep.call_count == 2
    # Check backoff durations (backoff_factor ** attempt)
    # Attempt 0: 2 ** 0 = 1.0s
    # Attempt 1: 2 ** 1 = 2.0s
    mock_sleep.assert_any_call(1.0)
    mock_sleep.assert_any_call(2.0)
    assert len(responses.calls) == 3


@responses.activate
def test_retry_on_connection_error(github_client, mocker, sample_user_profile):
    """Test that the client retries on network connection failures."""
    url = f"{github_client.BASE_URL}/users/{github_client.username}"
    mock_sleep = mocker.patch("time.sleep")

    responses.add(responses.GET, url, body=requests.exceptions.ConnectionError("Connection refused"))
    responses.add(responses.GET, url, json=sample_user_profile, status=200)

    data = github_client.get_user()
    assert data["login"] == "octocat"
    mock_sleep.assert_called_once_with(1.0)
    assert len(responses.calls) == 2


@responses.activate
def test_etag_conditional_caching(github_client, sample_user_profile):
    """Test that client caches responses and returns cache on HTTP 304."""
    url = f"{github_client.BASE_URL}/users/{github_client.username}"
    etag = 'W/"exampleetag"'

    # First request: 200 OK with ETag
    responses.add(
        responses.GET,
        url,
        json=sample_user_profile,
        status=200,
        headers={"ETag": etag}
    )

    # Fetch 1 - updates cache
    data1 = github_client.get_user()
    assert data1["login"] == "octocat"

    # Second request: 304 Not Modified
    responses.add(
        responses.GET,
        url,
        status=304,
        headers={"ETag": etag}
    )

    # Fetch 2 - should hit cache
    data2 = github_client.get_user()
    assert data2["login"] == "octocat"
    
    # Verify conditional request was sent
    assert len(responses.calls) == 2
    assert responses.calls[1].request.headers.get("If-None-Match") == etag


@responses.activate
def test_repositories_endpoints(github_client, sample_repositories):
    """Test the repository list endpoint."""
    url = f"{github_client.BASE_URL}/users/{github_client.username}/repos"
    responses.add(
        responses.GET,
        url,
        json=sample_repositories,
        status=200
    )

    repos = github_client.get_repositories()
    assert len(repos) == 2
    assert repos[0]["name"] == "Hello-World"


@responses.activate
def test_commits_endpoints(github_client, sample_commits):
    """Test the commits endpoint."""
    repo = "octocat/Hello-World"
    url = f"{github_client.BASE_URL}/repos/{repo}/commits"
    responses.add(
        responses.GET,
        url,
        json=sample_commits,
        status=200
    )

    commits = github_client.get_commits(repo)
    assert len(commits) == 1
    assert commits[0]["sha"] == "7fd66b83f5c5d27d6e40a0210214a521a021a221"


@responses.activate
def test_languages_endpoint(github_client, sample_languages):
    """Test the languages endpoint."""
    repo = "octocat/Hello-World"
    url = f"{github_client.BASE_URL}/repos/{repo}/languages"
    responses.add(
        responses.GET,
        url,
        json=sample_languages,
        status=200
    )

    langs = github_client.get_repository_languages(repo)
    assert langs["Python"] == 12534
    assert langs["HTML"] == 543
