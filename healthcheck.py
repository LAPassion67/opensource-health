
import json
import re
import sys
import urllib.request
import urllib.error


def get_github_data(url):
    match = re.match(
        r"https?://github\.com/([^/]+)/([^/#?]+)",
        url.strip()
    )

    if not match:
        raise ValueError("Invalid GitHub repository URL")

    owner, repo = match.groups()
    repo = repo.removesuffix(".git")

    api_url = f"https://api.github.com/repos/{owner}/{repo}"

    request = urllib.request.Request(
        api_url,
        headers={"Accept": "application/vnd.github+json"}
    )

    with urllib.request.urlopen(request, timeout=15) as response:
        return json.loads(response.read().decode("utf-8"))


def analyze_repository(url):
    data = get_github_data(url)

    report = {
        "name": data["full_name"],
        "description": data.get("description"),
        "stars": data["stargazers_count"],
        "forks": data["forks_count"],
        "open_issues": data["open_issues_count"],
        "language": data.get("language"),
        "license": (
            data["license"]["spdx_id"]
            if data.get("license") else "No license detected"
        ),
        "archived": data["archived"],
        "default_branch": data["default_branch"]
    }

    print("\n===== OpenSource Health =====")
    print(json.dumps(report, indent=4, ensure_ascii=False))
    print("=============================\n")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python healthcheck.py <GitHub repository URL>")
        sys.exit(1)

    try:
        analyze_repository(sys.argv[1])
    except urllib.error.HTTPError as error:
        print(f"GitHub API error: {error.code}")
    except Exception as error:
        print(f"Error: {error}")
      
