"""Helpers shared by the README sections."""
import json, os, re, sys, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def get(path):
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "profile-readme"}
    if os.environ.get("GITHUB_TOKEN"):
        headers["Authorization"] = "Bearer " + os.environ["GITHUB_TOKEN"]
    request = urllib.request.Request(f"https://api.github.com/repos/{path}", headers=headers)
    with urllib.request.urlopen(request, timeout=20) as response:
        return json.load(response)


def render(text, section, body):
    new, count = re.subn(rf"(<!-- {section}:start -->\n).*?(<!-- {section}:end -->)",
                         lambda m: f"{m[1]}{body}\n{m[2]}", text, flags=re.S)
    if count != 1:
        sys.exit(f"{section} markers missing or duplicated in README.md")
    return new
