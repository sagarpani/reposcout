import requests
from typing import NoReturn

from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from urllib.parse import urlparse

class GitHubAPIError(Exception):
    """Base exception for GitHub API errors."""


class GitHubNotFoundError(GitHubAPIError):
    """Raised when a GitHub repository cannot be found."""


class GitHubRateLimitError(GitHubAPIError):
    """Raised when GitHub API rate limits are exceeded."""

def _is_rate_limited(response: requests.Response) -> bool:
    """Determine whether a GitHub response indicates rate limiting."""

    if response.status_code == 429:
        return True

    if response.status_code != 403:
        return False

    if response.headers.get("X-RateLimit-Remaining") == "0":
        return True

    if response.headers.get("Retry-After") is not None:
        return True

    try:
        message = response.json().get("message", "").lower()
    except (ValueError, AttributeError):
        return False

    return "rate limit" in message

    
def _handle_http_error(error: requests.exceptions.HTTPError) -> NoReturn:
    """Translate GitHub HTTP errors into application-specific exceptions."""

    response = error.response

    if response is None:
        raise GitHubAPIError("GitHub returned an unsuccessful response.") from error

    if response.status_code == 404:
        raise GitHubNotFoundError("Repository not found or not accessible.") from error

    if _is_rate_limited(response):
        raise GitHubRateLimitError(
            "GitHub API rate limit exceeded. Please try again later."
        ) from error

    raise GitHubAPIError(
        f"GitHub API returned HTTP {response.status_code}."
    ) from error

GITHUB_API_BASE_URL = "https://api.github.com"

retry_strategy = Retry(
    total = 3,
    backoff_factor= 1,
    backoff_jitter= 0.5,
    status_forcelist= [429, 500, 502, 503, 504],
    allowed_methods= ["GET"],
    respect_retry_after_header= True,
    raise_on_status= False
)

adapter = HTTPAdapter(max_retries=retry_strategy)

session = requests.Session()

session.headers.update({
    "Accept": "application/vnd.github+json",
    "X-GitHub-Api-Version": "2026-03-10",
    "User-Agent": "RepoScout"
})

session.mount("https://", adapter)

def close_session() -> None:
    """Close the reusable GitHub API session."""
    session.close()


def fetch_repository(owner:str, repository: str) -> dict:
    """Fetch repository metadata from the GitHub API."""

    url = f"{GITHUB_API_BASE_URL}/repos/{owner}/{repository}"

    try:
        response = session.get(
            url,
            timeout= (5, 15)
        )

        response.raise_for_status()

    except requests.exceptions.HTTPError as error:
        _handle_http_error(error)

    except requests.exceptions.Timeout as error:
        raise GitHubAPIError("The request to GitHub timed out.") from error

    except requests.exceptions.ConnectionError as error:
        raise GitHubAPIError(
            "Could not connect to GitHub."
        ) from error

    except requests.exceptions.RequestException as error:
        raise GitHubAPIError(
            "GitHub request failed."
        ) from error

    try:
        data = response.json()

    except requests.exceptions.JSONDecodeError as error:
        raise GitHubAPIError(
            "GitHub returned an invalid JSON response."
        ) from error

    if not isinstance(data, dict):
        raise GitHubAPIError(
            "GitHub returned an unexpected response format."
        )

    return data



def parse_github_url(url: str) -> tuple[str, str]:
    """Validate a GitHub repository URL and extract its owner and name."""

    if not isinstance(url, str) or not url.strip():
        raise ValueError("GitHub URL cannot be empty.")

    parsed_url = urlparse(url.strip())

    if parsed_url.scheme != "https":
        raise ValueError("Only HTTPS GitHub URLs are supported.")

    if parsed_url.netloc.lower() != "github.com":
        raise ValueError("Please provide a valid github.com URL.")

    if parsed_url.query or parsed_url.fragment:
        raise ValueError("Query parameters and fragments are not allowed.")

    path_parts = parsed_url.path.strip("/").split("/")

    if len(path_parts) != 2 or not all(path_parts):
        raise ValueError("URL must point directly to a repository.")

    owner, repository = path_parts

    if repository.endswith(".git"):
        repository = repository[:-4]

    if not repository:
        raise ValueError("Repository name is invalid.")

    return owner, repository




