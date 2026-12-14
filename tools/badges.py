#!/usr/bin/env python3
"""Fills the hero's badges in a page with the app's numbers from the GitHub API: the latest
release, the nightly's date, the stars and the downloads. A value goes in a
`<b data-badge=NAME>` inside a link, and the link is marked `filled`: the hero's badges stay
hidden until then. Shields SVGs draw their text through the engine's SVG fonts, which Servo does not paint
reliably.

    tools/badges.py PAGE    # rewrites PAGE in place

GITHUB_TOKEN, when set, authenticates the requests.
"""

import html
import json
import os
import re
import sys
import urllib.request

REPO = "https://api.github.com/repos/mxmgorin/retsurf"
RELEASES = "/releases?per_page=100"
# A badge's value with the link around it, up to the value's end.
BADGE = re.compile(r'<a class="([^"]*)"([^>]*)>((?:(?!</a>).)*?)<b data-badge="(\w+)">[^<]*</b>', re.S)


def get(path):
    """Fetches one API path; returns its decoded JSON."""
    request = urllib.request.Request(REPO + path, headers={"Accept": "application/vnd.github+json"})
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        request.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(request) as response:
        return json.load(response)


def compact(n):
    """Shortens a count past a thousand to thousands; returns it as text."""
    if n < 1000:
        return str(n)
    return f"{n / 1000:.{1 if n < 10000 else 0}f}".removesuffix(".0") + "k"


def first(releases, test, what):
    """Finds the newest release that passes `test`; exits naming `what` when none does."""
    found = next((r for r in releases if test(r)), None)
    if found is None:
        sys.exit(f"badges: no {what} release in {RELEASES}")
    return found


def values():
    """Reads every badge's value from the API; returns them by badge name."""
    releases = get(RELEASES)
    return {
        "release": first(releases, lambda r: not r["draft"] and not r["prerelease"], "stable")["tag_name"],
        "nightly": first(releases, lambda r: r["tag_name"] == "nightly", "nightly")["published_at"][:10],
        "stars": compact(get("")["stargazers_count"]),
        "downloads": compact(sum(a["download_count"] for r in releases for a in r["assets"])),
    }


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    path = sys.argv[1]
    with open(path, encoding="utf-8") as f:
        page = f.read()
    found = values()

    def fill(match):
        classes, attrs, before, name = match.groups()
        if name not in found:
            sys.exit(f"badges: no value for badge {name!r}")
        if "filled" not in classes.split():
            classes += " filled"
        return f'<a class="{classes}"{attrs}>{before}<b data-badge="{name}">{html.escape(found[name])}</b>'

    filled, count = BADGE.subn(fill, page)
    if count != page.count("data-badge="):
        sys.exit(f"badges: {page.count('data-badge=') - count} badge(s) not inside a link")
    with open(path, "w", encoding="utf-8") as f:
        f.write(filled)
    print("badges:", ", ".join(f"{k} {v}" for k, v in found.items()))


if __name__ == "__main__":
    main()
