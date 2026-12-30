"""Refresh the live sections of README.md from public GitHub data."""
import re

from common import ROOT, get, render
from contributions import contributions

USER = "Adidimble"
PROJECTS = [
    ("software-factory", "Turns one sentence into a tested, reviewed pull request, using the AI you choose."),
    ("Home-NAS", "Self-hosted file storage with user roles and share links, on FastAPI and PostgreSQL."),
]
README = ROOT / "README.md"


def clean(message, limit=72):
    line = message.splitlines()[0].strip().rstrip(",.")
    if len(line) > limit:
        line = line[:limit].rsplit(" ", 1)[0].rstrip(",.") + "…"
    return re.sub(r"([\\`*_\[\]<>|@#])", r"\\\1", line)


def project(name, about):
    commits = get(f"{USER}/{name}/commits?per_page=20")
    last = next((c for c in commits if len(c["parents"]) < 2), commits[0])
    date = last["commit"]["committer"]["date"][:10]
    return (f"- **[{name}](https://github.com/{USER}/{name})**: {about}<br>"
            f"<sub>Latest, {date}: [{clean(last['commit']['message'])}]({last['html_url']})</sub>")


def practice():
    tree = get(f"{USER}/neetcode-submissions/git/trees/HEAD?recursive=1")["tree"]
    solved = {t["path"].rsplit("/", 1)[0] for t in tree if "/submission-" in t["path"]}
    return (f"- **[Algorithms practice](https://github.com/{USER}/neetcode-submissions)**: "
            f"{len(solved)} NeetCode problems worked on so far.")


if __name__ == "__main__":
    # Any failed request raises before the write, so the README keeps its last good version.
    live = "\n".join([project(*p) for p in PROJECTS] + [practice()])
    text = render(README.read_text(encoding="utf-8"), "live", live)
    text = render(text, "contributions", contributions(USER))
    README.write_text(text, encoding="utf-8", newline="\n")
