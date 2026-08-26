import requests


class GitHubClient:
    """Small client for communicating with the GitHub REST API."""

    BASE_URL = "https://api.github.com"
    API_VERSION = "2022-11-28"

    def __init__(self, username: str, token: str | None = None):
        self.username = username
        self.token = token

        self.session = requests.Session()

        self.session.headers.update(
            {
                "Accept": "application/vnd.github+json",
                "X-GitHub-Api-Version": self.API_VERSION,
                "User-Agent": "GitPulse/0.1",
            }
        )

        if self.token:
            self.session.headers.update(
                {
                    "Authorization": f"Bearer {self.token}",
                }
            )

    def get_user(self) -> dict:
        """Return information about the configured GitHub user."""

        url = f"{self.BASE_URL}/users/{self.username}"

        response = self.session.get(url, timeout=10)

        response.raise_for_status()

        return response.json()

    def get_events(self) -> list:
        """Return recent events for the configured GitHub user."""

        url = f"{self.BASE_URL}/users/{self.username}/events"

        response = self.session.get(url, timeout=10)

        response.raise_for_status()

        return response.json()