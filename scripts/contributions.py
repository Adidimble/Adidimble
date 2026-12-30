"""Build the open-source section from contributions.json.

To add a contribution, add its number and a short description to contributions.json.
A pull request shows up once it is merged. Star counts come from GitHub.
"""
import json

from common import ROOT, get


def contributions():
    entries = json.loads((ROOT / "contributions.json").read_text(encoding="utf-8"))
    repos = []
    for name, entry in entries.items():
        merged = {n: text for n, text in entry["pull_requests"].items() if get(f"{name}/pulls/{n}")["merged"]}
        if merged:
            repos.append((get(name)["stargazers_count"], name, entry["about"], merged))
    repos.sort(key=lambda repo: -repo[0])  # most stars first
    return "\n\n".join(block(*repo) for repo in repos)


def block(stars, name, about, merged):
    url = f"https://github.com/{name}"
    short = name.split("/")[1]
    step = 10 ** max(len(str(stars)) - 2, 0)  # 91,688 is shown as 91,000+
    badge = f"https://img.shields.io/github/stars/{name}?style=flat&color=0f766e&label=Stars"
    lines = [f"**{len(merged)} pull request{'s' if len(merged) > 1 else ''} merged into [{short}]({url})**, "
             f"{about} with **{stars // step * step:,}+ stars** "
             f'<a href="{url}/stargazers"><img src="{badge}" alt="{short} star count" align="center"></a>', ""]
    lines += [f"- **[#{n}]({url}/pull/{n})**: {text}" for n, text in merged.items()]
    return "\n".join(lines)
