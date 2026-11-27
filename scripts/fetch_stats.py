import sys
import urllib.request
from pathlib import Path

BASE = "https://github-readme-stats-rdok.vercel.app"
COMMON = "username=rdok&theme=gruvbox&hide_border=true"
CARD_TIMEOUT_SECONDS = 30

# github-readme-stats answers HTTP 200 even when it fails, with a card whose text reads
# "Something went wrong!". An expired token shows up as "Downtime due to GitHub API rate
# limiting", which is how the cards sat broken from 2026-09-12 with every run green.
# Check the token itself at {BASE}/api/status/pat-info.
ERROR_CARD_MARKER = "Something went wrong"

CARDS = {
    "stats/github-stats.svg": (
        f"{BASE}/api?{COMMON}&show_icons=true&count_private=true"
        f"&hide=stars,issues"
        f"&show=prs_merged_percentage"
        f"&custom_title=GitHub+Stats"
    ),
    "stats/top-langs.svg": (
        f"{BASE}/api/top-langs?{COMMON}&layout=compact&langs_count=6&card_width=437"
    ),
}


def validate_card(svg):
    if not svg.lstrip().startswith("<svg"):
        raise ValueError(f"Not an SVG: {svg[:80]!r}")
    if ERROR_CARD_MARKER in svg:
        raise ValueError(
            "The stats instance returned an error card. Check its token at "
            f"{BASE}/api/status/pat-info"
        )
    return svg


def fetch_card(url):
    with urllib.request.urlopen(url, timeout=CARD_TIMEOUT_SECONDS) as response:
        return response.read().decode("utf-8")


def main():
    failed_paths = []
    for path, url in CARDS.items():
        print(f"Fetching {path}...")
        try:
            svg = validate_card(fetch_card(url))
        except Exception as error:
            print(f"Kept the previous {path}: {error}", file=sys.stderr)
            failed_paths.append(path)
            continue
        Path(path).parent.mkdir(exist_ok=True)
        Path(path).write_text(svg, encoding="utf-8")

    if failed_paths:
        sys.exit(f"Failed to refresh: {', '.join(failed_paths)}")
    print("Done.")


if __name__ == "__main__":
    main()
