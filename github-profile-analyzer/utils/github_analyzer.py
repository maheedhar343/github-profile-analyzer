import os
import requests
from dotenv import load_dotenv

load_dotenv()

# ─────────────────────────────────────────────
#  Constants
# ─────────────────────────────────────────────

BASE_URL       = "https://api.github.com"
REPOS_LIMIT    = 100
TOP_REPOS_SHOW = 5
TOP_LANGS_SHOW = 6


# ─────────────────────────────────────────────
#  HTTP Layer  —  one place for all API calls
# ─────────────────────────────────────────────

def _build_headers() -> dict:
    """Build request headers. Attaches token if available in environment."""
    headers = {"Accept": "application/vnd.github.v3+json"}
    token = os.getenv("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"token {token}"
    return headers


def _get(url: str) -> dict | list:
    """
    Make a GET request to the GitHub API.
    Returns parsed JSON on success.
    Raises a descriptive ValueError on any failure.
    """
    try:
        response = requests.get(url, headers=_build_headers(), timeout=10)
    except requests.exceptions.Timeout:
        raise ValueError("Request timed out. GitHub API is taking too long — try again.")
    except requests.exceptions.ConnectionError:
        raise ValueError("No internet connection. Please check your network and try again.")

    if response.status_code == 404:
        raise ValueError("GitHub profile not found. Double-check the username.")
    if response.status_code == 403:
        raise ValueError("GitHub API rate limit exceeded. Wait a few minutes or add a token.")
    if response.status_code == 401:
        raise ValueError("Invalid GitHub token. Check your GITHUB_TOKEN environment variable.")
    if not response.ok:
        raise ValueError(f"GitHub API error (HTTP {response.status_code}). Try again later.")

    return response.json()


# ─────────────────────────────────────────────
#  Data Fetching  —  raw API responses
# ─────────────────────────────────────────────

def _fetch_profile(username: str) -> dict:
    """Fetch the raw user profile object from GitHub."""
    return _get(f"{BASE_URL}/users/{username}")


def _fetch_repos(username: str) -> list:
    """Fetch all public repositories for the user (up to REPOS_LIMIT)."""
    url = f"{BASE_URL}/users/{username}/repos?per_page={REPOS_LIMIT}&sort=updated"
    return _get(url)


# ─────────────────────────────────────────────
#  Data Processing  —  transform raw → clean
# ─────────────────────────────────────────────

def _process_repos(raw_repos: list) -> dict:
    """
    Walk through every repo once and extract:
      - total star count
      - language frequency map
      - sorted repo list (name, stars, language, description, url, forks)
    Returns a dict with all three so callers don't need to re-iterate.
    """
    total_stars = 0
    language_counts: dict[str, int] = {}
    repo_list = []

    for repo in raw_repos:
        stars    = repo.get("stargazers_count", 0)
        language = repo.get("language")          # can be None

        total_stars += stars

        if language:
            language_counts[language] = language_counts.get(language, 0) + 1

        repo_list.append({
            "name":        repo["name"],
            "stars":       stars,
            "language":    language or "N/A",
            "description": repo.get("description") or "No description",
            "url":         repo.get("html_url", "#"),
            "forks":       repo.get("forks_count", 0),
        })

    # Sort repos by stars descending once, reuse everywhere
    repo_list.sort(key=lambda r: r["stars"], reverse=True)

    return {
        "total_stars":     total_stars,
        "language_counts": language_counts,
        "sorted_repos":    repo_list,
    }


def _top_language(language_counts: dict) -> str:
    """Return the most-used language or 'N/A' if no data."""
    if not language_counts:
        return "N/A"
    return max(language_counts, key=language_counts.get)


def _ranked_languages(language_counts: dict) -> list[tuple]:
    """Return top N languages as [(lang, count), ...] sorted by count."""
    ranked = sorted(language_counts.items(), key=lambda x: x[1], reverse=True)
    return ranked[:TOP_LANGS_SHOW]


def _format_profile(raw: dict, username: str) -> dict:
    """Extract and normalise the fields we care about from the raw profile."""
    joined_year = raw.get("created_at", "")[:4] or "N/A"
    return {
        "username":     username,
        "name":         raw.get("name") or username,
        "avatar":       raw.get("avatar_url", ""),
        "bio":          raw.get("bio") or "No bio available.",
        "location":     raw.get("location") or "Unknown",
        "followers":    raw.get("followers", 0),
        "following":    raw.get("following", 0),
        "public_repos": raw.get("public_repos", 0),
        "github_url":   raw.get("html_url", "#"),
        "joined":       joined_year,
    }


# ─────────────────────────────────────────────
#  Insight Generation  —  human-readable summary
# ─────────────────────────────────────────────

def _generate_insight(followers: int, repo_count: int,
                       total_stars: int, top_lang: str) -> str:
    """
    Build a one-paragraph developer insight based on four signals:
    star count, repo count, primary language, and follower count.
    """
    parts = []

    # Signal 1: Community impact via stars
    if total_stars > 10_000:
        parts.append("🌟 Highly influential developer with massive community impact.")
    elif total_stars > 1_000:
        parts.append("⭐ Strong open-source presence with notable starred projects.")
    elif total_stars > 100:
        parts.append("📈 Growing developer with promising open-source contributions.")
    else:
        parts.append("🚀 Active developer building and exploring new projects.")

    # Signal 2: Output volume via repo count
    if repo_count > 50:
        parts.append(f"📦 Prolific contributor with {repo_count} public repositories.")
    elif repo_count > 10:
        parts.append(f"🔧 Well-rounded portfolio with {repo_count} repositories.")
    else:
        parts.append(f"🌱 Early-stage portfolio with {repo_count} repositories.")

    # Signal 3: Primary language
    if top_lang != "N/A":
        parts.append(f"💻 Primary stack centres around {top_lang}.")

    # Signal 4: Community reach via followers
    if followers > 5_000:
        parts.append("👥 Community leader — highly followed by other developers.")
    elif followers > 500:
        parts.append("👥 Well-connected in the developer community.")

    return "  ".join(parts)


# ─────────────────────────────────────────────
#  Public API  —  single entry point
# ─────────────────────────────────────────────

def analyze_profile(username: str) -> dict:
    """
    Full pipeline for a given GitHub username:

      1. Fetch  — pull raw data from GitHub API
      2. Process — transform repos into aggregated stats
      3. Assemble — merge profile + stats into one clean result dict

    Returns a result dict on success, or {"error": "..."} on failure.
    """
    # ── Step 1: Fetch ──────────────────────────────
    try:
        raw_profile = _fetch_profile(username)
        raw_repos   = _fetch_repos(username)
    except ValueError as e:
        return {"error": str(e)}

    # ── Step 2: Process ────────────────────────────
    repo_stats   = _process_repos(raw_repos)
    top_lang     = _top_language(repo_stats["language_counts"])
    top_repos    = repo_stats["sorted_repos"][:TOP_REPOS_SHOW]
    lang_chart   = _ranked_languages(repo_stats["language_counts"])
    profile_data = _format_profile(raw_profile, username)
    insight      = _generate_insight(
                       followers   = profile_data["followers"],
                       repo_count  = len(raw_repos),
                       total_stars = repo_stats["total_stars"],
                       top_lang    = top_lang,
                   )

    # ── Step 3: Assemble ───────────────────────────
    return {
        **profile_data,
        "repos":        len(raw_repos),
        "stars":        repo_stats["total_stars"],
        "top_language": top_lang,
        "top_repo":     top_repos[0]["name"] if top_repos else "N/A",
        "top_repos":    top_repos,
        "languages":    lang_chart,
        "insight":      insight,
    }
