"""Creates a punkdev-fyi repository from the template, or brings one into line.

    python3 tools/repository.py new NAME --description TEXT --issue TEXT --runs-on TEXT
        --tagline TEXT --banner FILE [--topics a,b] [--folder PATH] [--rehearse]
    python3 tools/repository.py settings NAME [--check]

`new` creates the repository from punkdev-fyi/template, clones it beside this
one, fills it in, pushes it, applies the settings and adds its row to the front
page, leaving the front page for you to commit. `--rehearse` does the local part
against a throwaway remote and touches nothing on GitHub.

`settings` applies the shared settings and the rules in rules/. With `--check` it
only lists what differs. Needs the gh command, signed in.
"""
import argparse
import datetime
import json
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

OWNER = "punkdev-fyi"
HERE = Path(__file__).resolve().parent.parent
FRONT_PAGE = HERE / "profile" / "README.md"
NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9-]{0,50}")
TOPIC = re.compile(r"[a-z0-9][a-z0-9-]{0,49}")
SETTINGS = {"has_issues": True, "has_wiki": False, "has_projects": False, "delete_branch_on_merge": True}
RULE_PARTS = ("name", "target", "enforcement", "conditions", "rules", "bypass_actors")
# Each of these answers 204, or "enabled": true, when it is on.
SWITCHES = {"private vulnerability reporting": "private-vulnerability-reporting",
            "Dependabot alerts": "vulnerability-alerts",
            "Dependabot security updates": "automated-security-fixes"}


def run(*command, cwd=None, text=None):
    result = subprocess.run(command, cwd=cwd, input=text, capture_output=True, text=True)
    if result.returncode:
        sys.exit(f"{' '.join(command[:5])} failed:\n{result.stdout}{result.stderr}")
    return result.stdout.strip()


def api(path, method="GET", body=None):
    command = ["gh", "api", "-X", method, path]
    if body is not None:
        command += ["--input", "-"]
    output = run(*command, text=None if body is None else json.dumps(body))
    return json.loads(output) if output else None


def is_on(name, switch):
    result = subprocess.run(["gh", "api", f"repos/{OWNER}/{name}/{switch}"], capture_output=True, text=True)
    if result.returncode:
        if "404" in result.stderr:
            return False
        sys.exit(result.stderr)
    return json.loads(result.stdout).get("enabled", True) if result.stdout.strip() else True


def sponsor_button(name, turn_on=False):
    """Whether the Sponsor button shows. Only the GraphQL API has this setting."""
    query = "query($o:String!,$n:String!){repository(owner:$o,name:$n){id hasSponsorshipsEnabled}}"
    found = json.loads(run("gh", "api", "graphql", "-f", f"query={query}", "-f", f"o={OWNER}", "-f", f"n={name}"))
    repository = found["data"]["repository"]
    if turn_on:
        change = ("mutation($id:ID!){updateRepository(input:{repositoryId:$id,hasSponsorshipsEnabled:true})"
                  "{repository{hasSponsorshipsEnabled}}}")
        run("gh", "api", "graphql", "-f", f"query={change}", "-f", f"id={repository['id']}")
    return repository["hasSponsorshipsEnabled"]


def settings(name, check):
    repository = f"repos/{OWNER}/{name}"
    differences = []
    current = api(repository)
    if any(current[key] != value for key, value in SETTINGS.items()):
        differences.append("features: " + ", ".join(k for k, v in SETTINGS.items() if current[k] != v))
        if not check:
            api(repository, "PATCH", SETTINGS)
    scanning = current.get("security_and_analysis") or {}
    wanted = {key: {"status": "enabled"} for key in ("secret_scanning", "secret_scanning_push_protection")}
    if any(scanning.get(key) != value for key, value in wanted.items()):
        differences.append("secret scanning")
        if not check:
            api(repository, "PATCH", {"security_and_analysis": wanted})
    for label, switch in SWITCHES.items():
        if not is_on(name, switch):
            differences.append(label)
            if not check:
                api(f"{repository}/{switch}", "PUT")
    if not sponsor_button(name):
        differences.append("sponsor button")
        if not check:
            sponsor_button(name, turn_on=True)
    # Rules are matched by what they protect, so a rule under another name is replaced, not doubled.
    existing = {}
    for entry in api(f"{repository}/rulesets"):
        if entry["target"] in existing:
            sys.exit(f"{name} has two sets of {entry['target']} rules; sort that out by hand first")
        existing[entry["target"]] = entry["id"]
    for path in sorted((HERE / "rules").glob("*.json")):
        rules = json.loads(path.read_text())
        number = existing.get(rules["target"])
        if number:
            live = api(f"{repository}/rulesets/{number}")
            if all(live.get(part) == rules[part] for part in RULE_PARTS):
                continue
        differences.append(f"{rules['name']} rules: {'different' if number else 'missing'}")
        if not check:
            if number:
                api(f"{repository}/rulesets/{number}", "PUT", rules)
            else:
                api(f"{repository}/rulesets", "POST", rules)
    verb = "differs" if check else "changed"
    print("\n".join(f"{name}: {verb}: {difference}" for difference in differences) or f"{name}: already in line")
    return differences


def fill_in(folder, options):
    values = {"{{NAME}}": options.name, "{{DESCRIPTION}}": options.description,
              "{{TAGLINE}}": options.tagline, "{{YEAR}}": str(datetime.date.today().year)}
    for path in folder.rglob("*"):
        if path.is_file() and ".git" not in path.relative_to(folder).parts:
            before = after = path.read_text()
            for blank, value in values.items():
                after = after.replace(blank, value)
            if after != before:
                path.write_text(after)
            if "{{" in after.replace("${{", ""):
                sys.exit(f"{path} still has a blank in it")
    (folder / "docs").mkdir(exist_ok=True)
    shutil.copyfile(options.banner, folder / "docs" / "banner.svg")
    run("git", "config", "core.hooksPath", ".githooks", cwd=folder)
    run("git", "add", ".", cwd=folder)
    run("git", "commit", "-m", "docs(readme): describe the project", "-m",
        "Fill in the name, description, licence year and security address, and add\nthe banner.", cwd=folder)
    run("git", "push", "origin", "main", cwd=folder)


def add_to_front_page(text, options):
    rows = [line for line in text.split("\n") if line.startswith("| [**")]
    if not rows:
        sys.exit("the front page has no table to add to")
    page = f"https://github.com/{OWNER}/{options.name}"
    checks = f"{page}/actions/workflows/ci.yml"
    badge = f"[![CI]({checks}/badge.svg?branch=main)]({checks}?query=branch%3Amain)"
    # update-versions.py writes the last cell, so the badge goes before it.
    row = f"| [**{options.name}**]({page}) | {options.issue} | {options.runs_on} | {badge} | No release yet |"
    return text.replace(rows[-1], f"{rows[-1]}\n{row}")


def new(options):
    topics = [topic for topic in options.topics.split(",") if topic]
    if not NAME.fullmatch(options.name):
        sys.exit("a name is letters, digits and hyphens")
    if any(not TOPIC.fullmatch(topic) for topic in topics):
        sys.exit("topics are lower case letters, digits and hyphens")
    for text in (options.description, options.issue, options.runs_on, options.tagline):
        if not text.strip() or re.search(r"[|\n]|\{\{", text):
            sys.exit(f"this must be one line, without | or blanks: {text!r}")
    if not Path(options.banner).is_file():
        sys.exit(f"there is no banner at {options.banner}")
    front_page = FRONT_PAGE.read_text()
    if f"[**{options.name}**]" in front_page:
        sys.exit(f"{options.name} is already on the front page")
    folder = Path(options.folder) if options.folder else HERE.parent / options.name
    if folder.exists():
        sys.exit(f"{folder} already exists")

    if options.rehearse:
        remote = folder.with_name(folder.name + "-remote.git")
        run("git", "clone", "--quiet", "--bare", str(HERE.parent / "template"), str(remote))
        run("git", "clone", "--quiet", str(remote), str(folder))
        fill_in(folder, options)
        print(add_to_front_page(front_page, options).split("| [**")[-1])
        print(f"Rehearsed in {folder}. Nothing on GitHub changed.")
        return
    run("gh", "repo", "create", f"{OWNER}/{options.name}", "--public", "--template", f"{OWNER}/template",
        "--description", options.description)
    # GitHub copies the template's files a moment after it answers.
    for _ in range(20):
        ready = subprocess.run(["gh", "api", f"repos/{OWNER}/{options.name}/contents/build.sh"], capture_output=True)
        if ready.returncode == 0:
            break
        time.sleep(2)
    else:
        sys.exit("the repository was created, but the template's files never arrived")
    run("git", "clone", "--quiet", f"https://github.com/{OWNER}/{options.name}.git", str(folder))
    fill_in(folder, options)
    if topics:
        api(f"repos/{OWNER}/{options.name}/topics", "PUT", {"names": topics})
    settings(options.name, check=False)
    FRONT_PAGE.write_text(add_to_front_page(front_page, options))
    print(f"Created https://github.com/{OWNER}/{options.name}, cloned to {folder}.")
    print("Its row is on the front page here, ready to commit.")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    create = commands.add_parser("new")
    create.add_argument("name")
    for option in ("--description", "--issue", "--runs-on", "--tagline", "--banner"):
        create.add_argument(option, required=True)
    create.add_argument("--topics", default="")
    create.add_argument("--folder")
    create.add_argument("--rehearse", action="store_true")
    align = commands.add_parser("settings")
    align.add_argument("name")
    align.add_argument("--check", action="store_true")
    options = parser.parse_args()
    if options.command == "new":
        new(options)
    else:
        differences = settings(options.name, options.check)
        sys.exit(1 if options.check and differences else 0)


if __name__ == "__main__":
    main()
