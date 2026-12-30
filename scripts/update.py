"""Refreshes the release and pull request lists in both READMEs. Standard library only."""

import json
import os
import re
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
USER = "langchou"
STATIONS = ["keel", "huma", "app-dissect", "vs-worktree-view", "claude-babel",
            "airProxyPool", "tesgazer", "marksync", "autolongfor"]
NAMES = {"keel": "Keel", "huma": "Huma", "vs-worktree-view": "Worktree View"}
SKIP_UPSTREAM = {"ddCat-main/cursor-auto-register"}
HEADERS = {
    "README.md": ("Project", "Version", "Date"),
    "README.zh-CN.md": ("项目", "版本", "日期"),
}


def get(path):
    request = urllib.request.Request(f"https://api.github.com/{path}", headers={"Accept": "application/vnd.github+json"})
    if token := os.environ.get("GITHUB_TOKEN"):
        request.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)


def departures():
    rows = []
    for repo in STATIONS:
        releases = [r for r in get(f"repos/{USER}/{repo}/releases?per_page=5") if not r["draft"]]
        if releases:
            latest = max(releases, key=lambda r: r["published_at"])
            rows.append((latest["published_at"][:10], NAMES.get(repo, repo), repo, latest["tag_name"], latest["html_url"]))
    return sorted(rows, reverse=True)


def connections(limit=6):
    query = urllib.parse.quote(f"is:pr is:merged is:public author:{USER} -user:{USER}")
    repos = {}
    for pr in get(f"search/issues?q={query}&sort=created&order=desc&per_page=50")["items"]:
        repo = pr["repository_url"].split("/repos/")[1]
        if repo not in SKIP_UPSTREAM:
            repos.setdefault(repo, []).append(pr)
    lines = []
    for repo, prs in list(repos.items())[:limit]:
        links = " ".join(f"[#{pr['number']}]({pr['html_url']})" for pr in prs)
        lines.append(f"- [{repo}](https://github.com/{repo}) {links}")
    return lines


def replace(text, name, lines):
    pattern = rf"(<!-- {name}:start -->\n).*?(<!-- {name}:end -->)"
    text, count = re.subn(pattern, lambda m: m[1] + "\n" + "\n".join(lines) + "\n\n" + m[2], text, flags=re.S)
    assert count == 1, f"{name} markers missing"
    return text


rows, upstream = departures(), connections()
for file, header in HEADERS.items():
    table = [f"| {' | '.join(header)} |", "| :-- | :-- | :-- |"]
    table += [f"| [{name}](https://github.com/{USER}/{repo}) | [{tag}]({url}) | {day} |"
              for day, name, repo, tag, url in rows]
    path = ROOT / file
    path.write_text(replace(replace(path.read_text(), "departures", table), "connections", upstream))
