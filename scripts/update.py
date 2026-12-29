"""Refresh the live section of README.md from public GitHub data."""
import json, os, re, sys, urllib.request
from pathlib import Path

USER = "Adidimble"
PROJECTS = [
    ("software-factory", "Turns one sentence into a tested, reviewed pull request, using the AI you choose."),
    ("Home-NAS", "Self-hosted file storage with user roles and share links, on FastAPI and PostgreSQL."),
]
README = Path(__file__).resolve().parent.parent / "README.md"


def get(path):
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "profile-readme"}
    if os.environ.get("GITHUB_TOKEN"):
        headers["Authorization"] = "Bearer " + os.environ["GITHUB_TOKEN"]
    request = urllib.request.Request(f"https://api.github.com/repos/{USER}/{path}", headers=headers)
    with urllib.request.urlopen(request, timeout=20) as response:
        return json.load(response)


def clean(message, limit=72):
    line = message.splitlines()[0].strip().rstrip(",.")
    if len(line) > limit:
        line = line[:limit].rsplit(" ", 1)[0].rstrip(",.") + "…"
    return re.sub(r"([\\`*_\[\]<>|@#])", r"\\\1", line)


def project(name, about):
    commits = get(f"{name}/commits?per_page=20")
    last = next((c for c in commits if len(c["parents"]) < 2), commits[0])
    date = last["commit"]["committer"]["date"][:10]
    return (f"- **[{name}](https://github.com/{USER}/{name})**: {about}<br>"
            f"<sub>Latest, {date}: [{clean(last['commit']['message'])}]({last['html_url']})</sub>")


def practice():
    tree = get("neetcode-submissions/git/trees/HEAD?recursive=1")["tree"]
    solved = {t["path"].rsplit("/", 1)[0] for t in tree if "/submission-" in t["path"]}
    return (f"- **[Algorithms practice](https://github.com/{USER}/neetcode-submissions)**: "
            f"{len(solved)} NeetCode problems worked on so far.")


def render(text, body):
    new, count = re.subn(r"(<!-- live:start -->\n).*?(<!-- live:end -->)",
                         lambda m: f"{m[1]}{body}\n{m[2]}", text, flags=re.S)
    if count != 1:
        sys.exit("live markers missing or duplicated in README.md")
    return new


if __name__ == "__main__":
    # Any failed request raises before the write, so the README keeps its last good version.
    body = "\n".join([project(*p) for p in PROJECTS] + [practice()])
    README.write_text(render(README.read_text(encoding="utf-8"), body), encoding="utf-8", newline="\n")
