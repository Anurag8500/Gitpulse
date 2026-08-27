import json
import logging
import time
from pathlib import Path
from typing import Any
import requests

logger = logging.getLogger("gitpulse.github_client")


class GitHubClient:
    """Resilient and cache-aware client for communicating with the GitHub REST API."""

    BASE_URL = "https://api.github.com"
    API_VERSION = "2022-11-28"

    def __init__(self, username: str, token: str | None = None, cache_path: str = "data/etags_cache.json"):
        self.username = username
        self.token = token
        self.cache_path = Path(cache_path)
        
        # Load conditional requests cache
        self.cache = self._load_cache()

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

    def _load_cache(self) -> dict:
        """Load conditional request etag cache from disk."""
        if self.cache_path.exists():
            try:
                with open(self.cache_path, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception as e:
                logger.warning(f"Failed to load ETag cache from {self.cache_path}: {e}")
        return {}

    def _save_cache(self) -> None:
        """Save conditional request etag cache to disk."""
        try:
            self.cache_path.parent.mkdir(parents=True, exist_ok=True)
            with open(self.cache_path, "w", encoding="utf-8") as f:
                json.dump(self.cache, f, indent=2)
        except Exception as e:
            logger.warning(f"Failed to save ETag cache to {self.cache_path}: {e}")

    def _request(
        self,
        url: str,
        params: dict | None = None,
        headers: dict | None = None,
        max_retries: int = 3,
        backoff_factor: float = 2.0,
    ) -> tuple[Any, requests.Response]:
        """Wrapper around requests.Session.get that handles rate limits, retries, and conditional caching."""
        headers = headers or {}
        params = params or {}

        # Create unique cache key from URL and sorted query parameters
        cache_key = url
        if params:
            sorted_params = sorted(params.items())
            param_str = "&".join(f"{k}={v}" for k, v in sorted_params)
            cache_key = f"{url}?{param_str}"

        # Setup conditional request headers if cached entry exists
        cached_entry = self.cache.get(cache_key)
        if cached_entry and "etag" in cached_entry:
            headers["If-None-Match"] = cached_entry["etag"]

        attempt = 0
        while attempt <= max_retries:
            try:
                response = self.session.get(url, params=params, headers=headers, timeout=10)

                # Check rate limits
                remaining = response.headers.get("X-RateLimit-Remaining")
                reset_time = response.headers.get("X-RateLimit-Reset")

                if remaining is not None and int(remaining) == 0:
                    if reset_time:
                        sleep_time = max(0, int(reset_time) - int(time.time())) + 1
                        logger.warning(
                            f"Rate limit exhausted. Sleeping for {sleep_time} seconds until reset..."
                        )
                        time.sleep(sleep_time)
                        continue  # Retry without incrementing standard network retry attempt

                # Handle 403 or 429 rate limit responses specifically
                if response.status_code in (403, 429):
                    # Validate if it's a rate limit block
                    if "rate limit" in response.text.lower() or (remaining is not None and int(remaining) == 0):
                        if reset_time:
                            sleep_time = max(0, int(reset_time) - int(time.time())) + 1
                            logger.warning(
                                f"Rate limit block ({response.status_code}). Sleeping for {sleep_time} seconds..."
                            )
                            time.sleep(sleep_time)
                            continue

                # Handle conditional 304 Not Modified response
                if response.status_code == 304:
                    if cached_entry:
                        logger.debug(f"304 Not Modified for {cache_key}. Serving from ETag cache.")
                        # Inject cached Link header back to response so pagination works
                        if "link_header" in cached_entry and cached_entry["link_header"]:
                            response.headers["Link"] = cached_entry["link_header"]
                        return cached_entry["data"], response
                    else:
                        logger.warning(
                            f"304 Not Modified received for {cache_key} but no cached data found. Retrying without cache."
                        )
                        headers.pop("If-None-Match", None)
                        continue

                # For 5xx errors, perform retry with backoff
                if 500 <= response.status_code < 600:
                    if attempt < max_retries:
                        sleep_time = backoff_factor ** attempt
                        logger.warning(
                            f"Server error {response.status_code} for {url}. Retrying in {sleep_time}s..."
                        )
                        time.sleep(sleep_time)
                        attempt += 1
                        continue
                    else:
                        response.raise_for_status()

                # Raise exceptions for other 4xx client errors
                response.raise_for_status()
                data = response.json()

                # Save 200 responses to cache if ETag is present
                etag = response.headers.get("ETag")
                if etag:
                    self.cache[cache_key] = {
                        "etag": etag,
                        "link_header": response.headers.get("Link"),
                        "data": data,
                    }
                    self._save_cache()

                return data, response

            except (requests.exceptions.ConnectionError, requests.exceptions.Timeout) as e:
                if attempt < max_retries:
                    sleep_time = backoff_factor ** attempt
                    logger.warning(
                        f"Network exception: {e} for {url}. Retrying in {sleep_time}s..."
                    )
                    time.sleep(sleep_time)
                    attempt += 1
                else:
                    logger.error(f"Network error on final attempt for {url}: {e}")
                    raise

    def _get_paginated(self, url: str, params: dict | None = None) -> list:
        """Fetch all pages of a paginated list endpoint."""
        all_items = []
        params = params or {}
        next_url = url

        while next_url:
            data, response = self._request(next_url, params=params)
            if isinstance(data, list):
                all_items.extend(data)
            else:
                logger.warning(f"Expected paginated response to be list, got {type(data)}.")
                if isinstance(data, dict):
                    all_items.append(data)

            # Subsequent URLs are fully qualified in next_url, so clear params
            params = {}
            next_url = response.links.get("next", {}).get("url")

        return all_items

    def get_user(self) -> dict:
        """Return profile information about the configured GitHub user."""
        url = f"{self.BASE_URL}/users/{self.username}"
        data, _ = self._request(url)
        return data

    def get_events(self, per_page: int = 100) -> list:
        """Return paginated recent activity events for the configured GitHub user."""
        url = f"{self.BASE_URL}/users/{self.username}/events"
        return self._get_paginated(url, params={"per_page": per_page})

    def get_repositories(self, per_page: int = 100) -> list:
        """Return paginated repository metadata for the configured GitHub user."""
        url = f"{self.BASE_URL}/users/{self.username}/repos"
        return self._get_paginated(url, params={"per_page": per_page})

    def get_commits(self, repo_name: str, per_page: int = 100) -> list:
        """Return paginated commit history for a specific repository (e.g. owner/repo)."""
        url = f"{self.BASE_URL}/repos/{repo_name}/commits"
        return self._get_paginated(url, params={"per_page": per_page})

    def get_repository_languages(self, repo_name: str) -> dict:
        """Return language size distribution dict for a specific repository."""
        url = f"{self.BASE_URL}/repos/{repo_name}/languages"
        data, _ = self._request(url)
        return data