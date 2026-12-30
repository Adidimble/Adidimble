"""Draw the open-source cards from contributions.json.

To add a contribution, add its number and a short description to contributions.json.
A pull request shows up once it is merged. Star counts come from GitHub.
"""
import json
import textwrap
from html import escape

from common import ROOT, get

CARDS = ROOT / "assets" / "contributions"
STAR = ("M8 .25a.75.75 0 0 1 .673.418l1.882 3.815 4.21.612a.75.75 0 0 1 .416 1.279l-3.046 2.97.719 4.192a.751.751 0 0 1"
        "-1.088.791L8 12.347l-3.766 1.98a.75.75 0 0 1-1.088-.79l.72-4.194L.818 6.374a.75.75 0 0 1 .416-1.28l4.21-.611"
        "L7.327.668A.75.75 0 0 1 8 .25Z")
MERGE = ("M5.45 5.154A4.25 4.25 0 0 0 9.25 7.5h1.378a2.251 2.251 0 1 1 0 1.5H9.25A5.734 5.734 0 0 1 5 7.123v3.505a2.25 "
         "2.25 0 1 1-1.5 0V5.372a2.25 2.25 0 1 1 1.95-.218ZM4.25 13.5a.75.75 0 1 0 0-1.5.75.75 0 0 0 0 1.5Zm8.5-4.5a.75"
         ".75 0 1 0 0-1.5.75.75 0 0 0 0 1.5ZM5 3.25a.75.75 0 1 0 0 .005V3.25Z")
STYLE = """
text{font-family:-apple-system,'Segoe UI',Helvetica,Arial,sans-serif;fill:#e6edf3}
.name{font-size:24px;font-weight:700}.owner{fill:#9da7b3;font-weight:400}.about{font-size:16px;fill:#9da7b3}
.stars{font-size:30px;font-weight:700;text-anchor:end}.label{font-size:13px;fill:#9da7b3;text-anchor:end}
.number{font-family:ui-monospace,Consolas,Menlo,monospace;font-size:17px;fill:#5eead4}.text{font-size:18px;fill:#c9d1d9}
"""


def contributions(user):
    """Write one card per project and return the README text that shows them."""
    entries = json.loads((ROOT / "contributions.json").read_text(encoding="utf-8"))
    projects = []
    for repo, entry in entries.items():
        merged = {n: text for n, text in entry["pull_requests"].items() if get(f"{repo}/pulls/{n}")["merged"]}
        if merged:
            projects.append((get(repo)["stargazers_count"], repo, entry["about"], merged))
    projects.sort(key=lambda project: -project[0])  # most stars first

    cards = {repo.replace("/", "-") + ".svg": card(*project) for project in projects for repo in [project[1]]}
    CARDS.mkdir(parents=True, exist_ok=True)
    for old in CARDS.glob("*.svg"):
        if old.name not in cards:
            old.unlink()
    for name, svg in cards.items():
        (CARDS / name).write_text(svg, encoding="utf-8", newline="\n")

    total = sum(len(merged) for *_, merged in projects)
    where = f"across {len(projects)} open-source projects" if len(projects) > 1 else "into open-source projects"
    blocks = [f"**{total} pull request{'s' if total != 1 else ''} merged** {where}."]
    for name, (_, repo, about, merged) in zip(cards, projects):
        alt = escape(f"{repo}, {about}. Merged: " + "; ".join(f"#{n} {text}" for n, text in merged.items()))
        link = f"https://github.com/{repo}/pulls?q=is%3Apr+is%3Amerged+author%3A{user}"
        blocks.append(f'<a href="{link}"><img src="assets/contributions/{name}" width="100%" alt="{alt}"></a>')
    return "\n\n".join(blocks)


def short(stars):
    if stars < 1000:
        return str(stars)
    return f"{stars / 1000:.0f}k" if stars >= 9950 else f"{stars / 1000:.1f}k"


def card(stars, repo, about, merged):
    owner, name = repo.split("/")
    rows, y = [], 124
    for number, text in merged.items():
        rows.append(f'<path transform="translate(40 {y - 14})" fill="#5eead4" d="{MERGE}"/>'
                    f'<text class="number" x="66" y="{y}">#{number}</text>')
        for line in textwrap.wrap(text, 72):
            rows.append(f'<text class="text" x="142" y="{y}">{escape(line)}</text>')
            y += 26
        y += 4
    height, count = y - 2, short(stars)
    star_x = 768 - sum(9 if c == "." else 17 for c in count)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 {height}" role="img" aria-label="{escape(repo)}">
<style>{STYLE}</style>
<rect x="1" y="1" width="838" height="{height - 2}" rx="14" fill="#0d131b" stroke="#2b3440"/>
<text class="name" x="40" y="46"><tspan class="owner">{escape(owner)} / </tspan>{escape(name)}</text>
<text class="about" x="40" y="72">{escape(about)}</text>
<path transform="translate({star_x} 27) scale(1.4)" fill="#e3b341" d="{STAR}"/>
<text class="stars" x="800" y="50">{count}</text><text class="label" x="800" y="72">GitHub stars</text>
<path d="M40 92H800" stroke="#2b3440"/>
{chr(10).join(rows)}
</svg>
"""
