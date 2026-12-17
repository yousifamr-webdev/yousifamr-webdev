import json
import os
import time
import urllib.error
import urllib.request
from datetime import datetime

# --- YOUR DETAILS ---
USERNAME = "yousifamr-webdev"
BIRTHDATE = datetime(2002, 6, 18)
# --------------------


def _get_json(url, headers):
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            return resp.status, json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        return e.code, None
    except Exception:
        return 0, None


def fetch_github_stats():
    token = os.environ.get("GITHUB_TOKEN")
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "neofetch-readme"}
    if token:
        headers["Authorization"] = f"Bearer {token}"

    repos_url = f"https://api.github.com/users/{USERNAME}/repos?per_page=100&type=owner"
    status, repos_data = _get_json(repos_url, headers)
    if status != 200 or not repos_data:
        print(f"Failed to fetch repositories. Status: {status}")
        return 0, 0, 0

    original_repos = [repo for repo in repos_data if not repo.get("fork", False)]
    total_repos = len(original_repos)
    total_commits = 0
    total_loc = 0

    for repo in original_repos:
        repo_name = repo["name"]
        stats_url = f"https://api.github.com/repos/{USERNAME}/{repo_name}/stats/contributors"

        retries = 3
        while retries > 0:
            s_code, contributors = _get_json(stats_url, headers)
            if s_code == 200:
                if contributors:
                    for contributor in contributors:
                        author = contributor.get("author")
                        if author and author.get("login", "").lower() == USERNAME.lower():
                            total_commits += contributor.get("total", 0)
                            for week in contributor.get("weeks", []):
                                total_loc += week.get("a", 0)
                break
            elif s_code == 202:
                time.sleep(3)
                retries -= 1
            else:
                break

    return total_repos, total_commits, total_loc


def calculate_age():
    now = datetime.now()
    years = now.year - BIRTHDATE.year
    months = now.month - BIRTHDATE.month
    days = now.day - BIRTHDATE.day

    if days < 0:
        months -= 1
        days += 30
    if months < 0:
        years -= 1
        months += 12

    return f"{years}y {months}m {days}d"


def main():
    repos, commits, loc = fetch_github_stats()
    uptime_str = calculate_age()
    formatted_commits = f"{commits:,}"
    formatted_loc = f"{loc:,}"

    svg_template = f"""<svg width="720" height="390" viewBox="0 0 720 390" fill="none" xmlns="http://www.w3.org/2000/svg">
  <style>
    .frame {{ fill: #ffffff; stroke: #d0d7de; stroke-width: 1; }}
    .titlebar {{ fill: #f6f8fa; }}
    .titlebar-border {{ stroke: #d0d7de; stroke-width: 1; }}
    .win-title {{ font-family: "SFMono-Regular", Consolas, "Liberation Mono", Menlo, monospace; font-size: 12px; fill: #57606a; }}
    .mono {{ font-family: "SFMono-Regular", Consolas, "Liberation Mono", Menlo, monospace; font-size: 13px; fill: #24292f; }}
    .prompt {{ fill: #0969da; font-weight: 700; }}
    .key {{ fill: #0969da; font-weight: 600; }}
    .section {{ fill: #6e7781; font-size: 11.5px; letter-spacing: 0.06em; font-weight: 600; }}
    .muted {{ fill: #57606a; }}
    .divider {{ stroke: #e5e7eb; stroke-width: 1; }}
    .stat-box {{ fill: #f6f8fa; stroke: #d0d7de; stroke-width: 1; }}
    .stat-val {{ font-family: "SFMono-Regular", Consolas, "Liberation Mono", Menlo, monospace; font-size: 15px; font-weight: 700; fill: #24292f; }}
    .stat-lbl {{ font-family: "SFMono-Regular", Consolas, "Liberation Mono", Menlo, monospace; font-size: 11px; fill: #57606a; }}

    @media (prefers-color-scheme: dark) {{
      .frame {{ fill: #0d1117; stroke: #30363d; }}
      .titlebar {{ fill: #161b22; }}
      .titlebar-border {{ stroke: #30363d; }}
      .win-title {{ fill: #8b949e; }}
      .mono {{ fill: #e6edf3; }}
      .prompt {{ fill: #d9b8ff; }}
      .key {{ fill: #79c0ff; }}
      .section {{ fill: #8b949e; }}
      .muted {{ fill: #8b949e; }}
      .divider {{ stroke: #21262d; }}
      .stat-box {{ fill: #161b22; stroke: #30363d; }}
      .stat-val {{ fill: #e6edf3; }}
      .stat-lbl {{ fill: #8b949e; }}
    }}
  </style>

  <!-- Terminal Window -->
  <rect x="0.5" y="0.5" width="719" height="389" rx="10" class="frame"/>
  <path d="M1 10C1 4.477 5.477 0 11 0H709C714.523 0 719 4.477 719 10V36H1V10Z" class="titlebar"/>
  <line x1="1" y1="36" x2="719" y2="36" class="titlebar-border"/>

  <!-- Traffic lights -->
  <circle cx="20" cy="18" r="5.5" fill="#ff5f56"/>
  <circle cx="38" cy="18" r="5.5" fill="#ffbd2e"/>
  <circle cx="56" cy="18" r="5.5" fill="#27c93f"/>
  <text x="360" y="22" text-anchor="middle" class="win-title">yousifamr-webdev — neofetch</text>

  <!-- Command Header -->
  <text x="28" y="64" class="mono"><tspan class="prompt">❯</tspan> <tspan class="muted">neofetch --user</tspan> <tspan class="prompt">yousifamr-webdev</tspan></text>
  <line x1="28" y1="76" x2="692" y2="76" class="divider"/>

  <!-- System -->
  <text x="28" y="98" class="mono section">SYSTEM</text>
  <text x="28" y="120" class="mono"><tspan class="key">Role:</tspan>       Full-Stack Software Engineer</text>
  <text x="28" y="140" class="mono"><tspan class="key">Location:</tspan>   Cairo, Egypt</text>
  <text x="28" y="160" class="mono"><tspan class="key">OS / IDE:</tspan>   Caffeine · VS Code</text>
  <text x="28" y="180" class="mono"><tspan class="key">Uptime:</tspan>     {uptime_str}</text>

  <!-- Stack -->
  <text x="28" y="212" class="mono section">STACK</text>
  <text x="28" y="234" class="mono"><tspan class="key">Languages:</tspan>  TypeScript, JavaScript, PHP, SQL</text>
  <text x="28" y="254" class="mono"><tspan class="key">Backend:</tspan>    NestJS, Express, Laravel, GraphQL, Socket.IO</text>
  <text x="28" y="274" class="mono"><tspan class="key">Frontend:</tspan>   React, Next.js, Tailwind CSS</text>
  <text x="28" y="294" class="mono"><tspan class="key">Data/Infra:</tspan> MongoDB, PostgreSQL, Redis, Docker, AWS S3</text>

  <!-- Stats Cards -->
  <rect x="28" y="318" width="142" height="50" rx="6" class="stat-box"/>
  <text x="42" y="340" class="stat-val">{repos}</text>
  <text x="42" y="357" class="stat-lbl">Repositories</text>

  <rect x="182" y="318" width="142" height="50" rx="6" class="stat-box"/>
  <text x="196" y="340" class="stat-val">{formatted_commits}</text>
  <text x="196" y="357" class="stat-lbl">Commits</text>

  <rect x="336" y="318" width="166" height="50" rx="6" class="stat-box"/>
  <text x="350" y="340" class="stat-val">{formatted_loc}</text>
  <text x="350" y="357" class="stat-lbl">Lines Added</text>

  <!-- Neofetch color swatches -->
  <rect x="526" y="330" width="22" height="12" rx="2" fill="#ff5f56"/>
  <rect x="552" y="330" width="22" height="12" rx="2" fill="#ffbd2e"/>
  <rect x="578" y="330" width="22" height="12" rx="2" fill="#27c93f"/>
  <rect x="604" y="330" width="22" height="12" rx="2" fill="#58a6ff"/>
  <rect x="630" y="330" width="22" height="12" rx="2" fill="#d9b8ff"/>
  <rect x="656" y="330" width="22" height="12" rx="2" fill="#79c0ff"/>

  <text x="526" y="362" class="mono muted" style="font-size: 11.5px;">contact@yousifamr.com</text>
</svg>
"""

    with open("neofetch.svg", "w", encoding="utf-8", newline="\n") as f:
        f.write(svg_template)


if __name__ == "__main__":
    main()
