import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, List
try:
    from .github_client import GitHubClient
except ImportError:
    from github_client import GitHubClient

logger = logging.getLogger("gitpulse.data_collector")


class DataCollector:
    """Coordinates and orchestrates raw data collection from the GitHub API."""

    def __init__(self, client: GitHubClient, output_dir: str = "data/raw"):
        self.client = client
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def _save_json(self, data: Any, filename: str) -> None:
        """Helper to serialize and save collected data to a timestamped file."""
        file_path = self.output_dir / filename
        try:
            with open(file_path, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2)
            logger.info(f"Successfully saved {filename} to {self.output_dir}")
        except Exception as e:
            logger.error(f"Failed to save data to {filename}: {e}")

    def collect_all(self) -> Dict[str, Any]:
        """
        Coordinates the collection of user profile, events, repositories, and commits/languages.
        Handles partial failures gracefully, ensuring that failure in one endpoint doesn't abort others.
        """
        timestamp = datetime.now().strftime("%Y-%m-%d")
        logger.info(f"Starting data collection for username '{self.client.username}' on {timestamp}")

        results: Dict[str, Any] = {
            "user": None,
            "events": None,
            "repos": None,
            "commits": None
        }

        # 1. Fetch user profile
        try:
            logger.info("Fetching user profile...")
            user_data = self.client.get_user()
            self._save_json(user_data, f"github_user_{timestamp}.json")
            results["user"] = user_data
        except Exception as e:
            logger.error(f"Failed to collect user profile: {e}", exc_info=True)

        # 2. Fetch events
        try:
            logger.info("Fetching activity events...")
            events_data = self.client.get_events()
            self._save_json(events_data, f"github_events_{timestamp}.json")
            results["events"] = events_data
        except Exception as e:
            logger.error(f"Failed to collect activity events: {e}", exc_info=True)

        # 3. Fetch repositories
        repos_data = None
        try:
            logger.info("Fetching repositories list...")
            repos_data = self.client.get_repositories()
            self._save_json(repos_data, f"github_repos_{timestamp}.json")
            results["repos"] = repos_data
        except Exception as e:
            logger.error(f"Failed to collect repositories list: {e}", exc_info=True)

        # 4. Fetch commits and languages per repository
        if repos_data:
            commits_map: Dict[str, Any] = {}
            for repo in repos_data:
                repo_name = repo.get("full_name")
                if not repo_name:
                    continue

                logger.info(f"Processing repository: {repo_name}")
                repo_commits: List[Any] = []
                repo_languages: Dict[str, Any] = {}

                # Attempt to get commits
                try:
                    logger.info(f"Fetching commits for {repo_name}...")
                    repo_commits = self.client.get_commits(repo_name)
                except Exception as e:
                    logger.warning(f"Could not retrieve commits for repo '{repo_name}': {e}")
                    # Continue to try languages, this counts as a graceful partial failure

                # Attempt to get languages
                try:
                    logger.info(f"Fetching language breakdown for {repo_name}...")
                    repo_languages = self.client.get_repository_languages(repo_name)
                except Exception as e:
                    logger.warning(f"Could not retrieve language data for repo '{repo_name}': {e}")

                # Store if we collected anything for this repo
                if repo_commits or repo_languages:
                    commits_map[repo_name] = {
                        "commits": repo_commits,
                        "languages": repo_languages,
                    }

            if commits_map:
                self._save_json(commits_map, f"github_commits_{timestamp}.json")
                results["commits"] = commits_map
            else:
                logger.warning("No commits or languages were successfully retrieved for any repository.")
        else:
            logger.warning("No repositories found or repository fetch failed; skipping commits/languages phase.")

        logger.info("Completed data collection execution run.")
        return results
