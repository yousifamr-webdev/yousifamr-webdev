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


COMMON_STYLES = """
    .frame { fill: #F8FAFC; stroke: #E2E8F0; stroke-width: 1; }
    .titlebar { fill: #FFFFFF; }
    .titlebar-border { stroke: #E2E8F0; stroke-width: 1; }
    .win-title { font-family: "SFMono-Regular", Consolas, "Liberation Mono", Menlo, monospace; font-size: 12px; fill: #64748B; }
    .mono { font-family: "SFMono-Regular", Consolas, "Liberation Mono", Menlo, monospace; font-size: 13.5px; fill: #0F172A; }
    .prompt { fill: #263BAA; font-weight: 700; }
    .key { fill: #263BAA; font-weight: 600; }
    .section { fill: #64748B; font-size: 11px; letter-spacing: 0.08em; font-weight: 600; }
    .muted { fill: #64748B; }
    .divider { stroke: #E2E8F0; stroke-width: 1; }
    .stat-box { fill: #FFFFFF; stroke: #E2E8F0; stroke-width: 1; }
    .stat-val { font-family: "SFMono-Regular", Consolas, "Liberation Mono", Menlo, monospace; font-size: 16px; font-weight: 700; fill: #0F172A; }
    .stat-lbl { font-family: "SFMono-Regular", Consolas, "Liberation Mono", Menlo, monospace; font-size: 11px; fill: #64748B; }
    .watermark { fill: #263BAA; opacity: 0.045; }

    @media (prefers-color-scheme: dark) {
      .frame { fill: #0D0D0D; stroke: #262626; }
      .titlebar { fill: #171717; }
      .titlebar-border { stroke: #262626; }
      .win-title { fill: #9CA3AF; }
      .mono { fill: #F3F4F6; }
      .prompt { fill: #D9B8FF; }
      .key { fill: #D9B8FF; }
      .section { fill: #9CA3AF; }
      .muted { fill: #9CA3AF; }
      .divider { stroke: #262626; }
      .stat-box { fill: #171717; stroke: #262626; }
      .stat-val { fill: #F3F4F6; }
      .stat-lbl { fill: #9CA3AF; }
      .watermark { fill: #D9B8FF; opacity: 0.055; }
    }
"""

# Exact YA Geometric Monogram from WatermarkMonogram.tsx (viewBox 360 385 385 315)
YA_MONOGRAM_PATHS = """
    <g transform="matrix(1.2383915,0,0,1.2383915,-135.15622,-128.7314)">
      <g transform="translate(-12.91562,1.1333669)">
        <g transform="matrix(1.2431085,0,0,1.2431085,-135.92696,-109.26847)">
          <path d="m 626.41563,562.81904 -12.39764,-29.82412 h -52.33562 l -17.21714,29.82412 z"/>
          <path d="m 446.52138,424.49293 58.94428,115.87296 -18.93049,35.88955 -22.78661,42.01676 h 37.90041 l 81.7372,-153.68505 26.06392,62.69789 11.48952,27.63949 11.38226,27.6395 14.42301,35.70817 h 38.92871 L 616.78067,453.37364 h -0.005 L 604.7105,424.49293 h -20.18906 -20.19063 l -39.44917,77.69024 -39.11008,-77.69024 z"/>
        </g>
      </g>
    </g>
"""


def build_desktop_svg(repos, formatted_commits, formatted_loc, uptime_str):
    return f"""<svg width="840" height="378" viewBox="0 0 840 378" fill="none" xmlns="http://www.w3.org/2000/svg">
  <style>{COMMON_STYLES}</style>
  <defs>
    <clipPath id="body-clip-desktop">
      <rect x="1" y="36" width="838" height="341" rx="9"/>
    </clipPath>
  </defs>

  <rect x="0.5" y="0.5" width="839" height="377" rx="10" class="frame"/>
  <path d="M1 10C1 4.477 5.477 0 11 0H829C834.523 0 839 4.477 839 10V36H1V10Z" class="titlebar"/>
  <line x1="1" y1="36" x2="839" y2="36" class="titlebar-border"/>

  <!-- Oversized cropped YA watermark on right -->
  <g clip-path="url(#body-clip-desktop)">
    <g transform="translate(525, 10) scale(1.38)" class="watermark">
      <g transform="translate(-360, -385)">
        {YA_MONOGRAM_PATHS}
      </g>
    </g>
  </g>

  <circle cx="20" cy="18" r="5.5" fill="#ff5f56"/>
  <circle cx="38" cy="18" r="5.5" fill="#ffbd2e"/>
  <circle cx="56" cy="18" r="5.5" fill="#27c93f"/>
  <text x="420" y="22" text-anchor="middle" class="win-title">yousifamr-webdev — neofetch</text>

  <text x="28" y="64" class="mono"><tspan class="prompt">❯</tspan> <tspan class="muted">neofetch --user</tspan> <tspan class="prompt">yousifamr-webdev</tspan></text>
  <line x1="28" y1="76" x2="812" y2="76" class="divider"/>

  <!-- Two-column info layout -->
  <text x="28" y="100" class="mono section">SYSTEM</text>
  <text x="28" y="122" class="mono"><tspan class="key">Role:</tspan>      Full-Stack Software Engineer</text>
  <text x="28" y="144" class="mono"><tspan class="key">Location:</tspan>  Cairo, Egypt</text>
  <text x="28" y="166" class="mono"><tspan class="key">OS / IDE:</tspan>  Caffeine · VS Code</text>
  <text x="28" y="188" class="mono"><tspan class="key">Uptime:</tspan>    {uptime_str}</text>

  <text x="410" y="100" class="mono section">STACK</text>
  <text x="410" y="122" class="mono"><tspan class="key">Languages:</tspan> TypeScript, JS, PHP, SQL</text>
  <text x="410" y="144" class="mono"><tspan class="key">Backend:</tspan>   NestJS, Express, Laravel</text>
  <text x="410" y="166" class="mono"><tspan class="key">Frontend:</tspan>  React, Next.js, Tailwind</text>
  <text x="410" y="188" class="mono"><tspan class="key">Infra:</tspan>     MongoDB, Postgres, Redis, S3</text>

  <line x1="28" y1="214" x2="812" y2="214" class="divider"/>

  <!-- Stats Cards -->
  <text x="28" y="238" class="mono section">GITHUB ACTIVITY</text>
  <rect x="28" y="252" width="184" height="58" rx="7" class="stat-box"/>
  <text x="44" y="278" class="stat-val">{repos}</text>
  <text x="44" y="297" class="stat-lbl">Repositories</text>

  <rect x="226" y="252" width="184" height="58" rx="7" class="stat-box"/>
  <text x="242" y="278" class="stat-val">{formatted_commits}</text>
  <text x="242" y="297" class="stat-lbl">Commits</text>

  <rect x="424" y="252" width="204" height="58" rx="7" class="stat-box"/>
  <text x="440" y="278" class="stat-val">{formatted_loc}</text>
  <text x="440" y="297" class="stat-lbl">Lines Added</text>

  <!-- Neofetch color swatches -->
  <rect x="652" y="275" width="22" height="12" rx="2" fill="#ff5f56"/>
  <rect x="679" y="275" width="22" height="12" rx="2" fill="#ffbd2e"/>
  <rect x="706" y="275" width="22" height="12" rx="2" fill="#27c93f"/>
  <rect x="733" y="275" width="22" height="12" rx="2" fill="#58a6ff"/>
  <rect x="760" y="275" width="22" height="12" rx="2" fill="#D9B8FF"/>
  <rect x="787" y="275" width="22" height="12" rx="2" fill="#E8D4FF"/>

  <text x="28" y="346" class="mono muted" style="font-size: 12px;">Auto-updated daily via GitHub Actions</text>
  <text x="812" y="346" text-anchor="end" class="mono muted" style="font-size: 12px;">yousifamr.com</text>
</svg>
"""


def build_mobile_svg(repos, formatted_commits, formatted_loc, uptime_str):
    return f"""<svg width="390" height="456" viewBox="0 0 390 456" fill="none" xmlns="http://www.w3.org/2000/svg">
  <style>{COMMON_STYLES}</style>
  <defs>
    <clipPath id="body-clip-mobile">
      <rect x="1" y="36" width="388" height="419" rx="9"/>
    </clipPath>
  </defs>

  <rect x="0.5" y="0.5" width="389" height="455" rx="10" class="frame"/>
  <path d="M1 10C1 4.477 5.477 0 11 0H379C384.523 0 389 4.477 389 10V36H1V10Z" class="titlebar"/>
  <line x1="1" y1="36" x2="389" y2="36" class="titlebar-border"/>

  <!-- Full-height oversized cropped YA watermark on right -->
  <g clip-path="url(#body-clip-mobile)">
    <g transform="translate(135, 28) scale(1.42)" class="watermark">
      <g transform="translate(-360, -385)">
        {YA_MONOGRAM_PATHS}
      </g>
    </g>
  </g>

  <circle cx="20" cy="18" r="5" fill="#ff5f56"/>
  <circle cx="36" cy="18" r="5" fill="#ffbd2e"/>
  <circle cx="52" cy="18" r="5" fill="#27c93f"/>
  <text x="210" y="22" text-anchor="middle" class="win-title">neofetch</text>

  <text x="20" y="62" class="mono"><tspan class="prompt">❯</tspan> <tspan class="muted">neofetch</tspan> <tspan class="prompt">yousifamr-webdev</tspan></text>
  <line x1="20" y1="74" x2="370" y2="74" class="divider"/>

  <text x="20" y="96" class="mono section">SYSTEM</text>
  <text x="20" y="118" class="mono"><tspan class="key">Role:</tspan>     Full-Stack Engineer</text>
  <text x="20" y="138" class="mono"><tspan class="key">Location:</tspan> Cairo, Egypt</text>
  <text x="20" y="158" class="mono"><tspan class="key">OS / IDE:</tspan> Caffeine · VS Code</text>
  <text x="20" y="178" class="mono"><tspan class="key">Uptime:</tspan>   {uptime_str}</text>

  <text x="20" y="210" class="mono section">STACK</text>
  <text x="20" y="232" class="mono"><tspan class="key">Langs:</tspan>    TS, JS, PHP, SQL</text>
  <text x="20" y="252" class="mono"><tspan class="key">Backend:</tspan>  NestJS, Express, Laravel</text>
  <text x="20" y="272" class="mono"><tspan class="key">Frontend:</tspan> React, Next.js, Tailwind</text>
  <text x="20" y="292" class="mono"><tspan class="key">Infra:</tspan>    Mongo, Postgres, Redis, S3</text>

  <line x1="20" y1="312" x2="370" y2="312" class="divider"/>

  <rect x="20" y="330" width="106" height="58" rx="7" class="stat-box"/>
  <text x="32" y="356" class="stat-val">{repos}</text>
  <text x="32" y="374" class="stat-lbl">Repos</text>

  <rect x="136" y="330" width="106" height="58" rx="7" class="stat-box"/>
  <text x="148" y="356" class="stat-val">{formatted_commits}</text>
  <text x="148" y="374" class="stat-lbl">Commits</text>

  <rect x="252" y="330" width="118" height="58" rx="7" class="stat-box"/>
  <text x="264" y="356" class="stat-val">{formatted_loc}</text>
  <text x="264" y="374" class="stat-lbl">Lines Added</text>

  <rect x="20" y="412" width="22" height="10" rx="2" fill="#ff5f56"/>
  <rect x="47" y="412" width="22" height="10" rx="2" fill="#ffbd2e"/>
  <rect x="74" y="412" width="22" height="10" rx="2" fill="#27c93f"/>
  <rect x="101" y="412" width="22" height="10" rx="2" fill="#58a6ff"/>
  <rect x="128" y="412" width="22" height="10" rx="2" fill="#D9B8FF"/>
  <rect x="155" y="412" width="22" height="10" rx="2" fill="#E8D4FF"/>

  <text x="370" y="421" text-anchor="end" class="mono muted" style="font-size: 11.5px;">yousifamr.com</text>
</svg>
"""


def main():
    repos, commits, loc = fetch_github_stats()
    uptime_str = calculate_age()
    formatted_commits = f"{commits:,}"
    formatted_loc = f"{loc:,}"

    with open("neofetch.svg", "w", encoding="utf-8", newline="\n") as f:
        f.write(build_desktop_svg(repos, formatted_commits, formatted_loc, uptime_str))

    with open("neofetch-mobile.svg", "w", encoding="utf-8", newline="\n") as f:
        f.write(build_mobile_svg(repos, formatted_commits, formatted_loc, uptime_str))


if __name__ == "__main__":
    main()
