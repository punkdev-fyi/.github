"""Updates the version numbers in the front page's table from GitHub's releases.

Usage: python tools/update-versions.py profile/README.md

A row's last cell becomes a link to its repository's latest release. A
repository with no release keeps whatever its cell says. Any other failure
stops the run and changes nothing.
"""
import json
import os
import re
import sys
import urllib.error
import urllib.request

ROW = re.compile(r"^(\| \[\*\*.+?\*\*\]\(https://github\.com/([\w.-]+/[\w.-]+)\) \|.*\| )([^|]*)( \|)$", re.M)
TAG = re.compile(r"v?\d[\w.+-]{0,40}")


def latest_tag(repository):
    request = urllib.request.Request(
        f"https://api.github.com/repos/{repository}/releases/latest",
        headers={"Accept": "application/vnd.github+json"})
    if token := os.environ.get("GITHUB_TOKEN"):
        request.add_header("Authorization", f"Bearer {token}")
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            tag = json.load(response)["tag_name"]
    except urllib.error.HTTPError as error:
        if error.code == 404:
            return None
        raise
    if not TAG.fullmatch(tag):
        raise ValueError(f"{repository}: {tag!r} does not look like a version")
    return tag


def update(text, find_tag):
    def replace(row):
        start, repository, status, end = row.groups()
        if tag := find_tag(repository):
            status = f"[{tag}](https://github.com/{repository}/releases/latest)"
        return start + status + end

    updated, rows = ROW.subn(replace, text)
    if not rows:
        raise ValueError("no tools found in the table")
    return updated


def main():
    path = sys.argv[1]
    with open(path, encoding="utf-8") as file:
        before = file.read()
    after = update(before, latest_tag)
    if after == before:
        print("Every version is current.")
        return
    with open(path, "w", encoding="utf-8") as file:
        file.write(after)
    print("Updated the table.")


if __name__ == "__main__":
    main()
