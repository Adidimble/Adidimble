"""Refresh the live section of README.md from public GitHub data."""
from common import ROOT, render
from contributions import contributions

USER = "Adidimble"
README = ROOT / "README.md"

if __name__ == "__main__":
    # Any failed request raises before the write, so the README keeps its last good version.
    text = render(README.read_text(encoding="utf-8"), "contributions", contributions(USER))
    README.write_text(text, encoding="utf-8", newline="\n")
