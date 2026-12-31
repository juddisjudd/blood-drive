"""Writes release notes for a tag from the commits since the tag before it: release-notes.py v1.2.3"""
import re
import subprocess
import sys

REPO = "https://github.com/juddisjudd/blood-drive"
UNSEEN = ("docs/", "film/", "live/", "scripts/", ".github/")
UNSEEN_FILES = ("README.md", "NOTICES.md", "LICENSE", ".gitignore", ".gitattributes")


def git(*args):
    return subprocess.run(["git", *args], check=True, capture_output=True, encoding="utf-8").stdout


def points(body):
    """Each bullet or sentence of a commit message as one line."""
    out = []
    for part in re.split(r"\n\s*\n|\n(?=[-*] )", body.strip()):
        text = " ".join(part.split())
        if re.match(r"[-*] ", text):
            out.append(text[2:])
        elif text:
            out += re.split(r"(?<=[.!?]) (?=[A-Z\"])", text)
    return [p for p in out if not re.match(r"[A-Z][\w-]+-by: ", p)]


def entry(commit):
    subject, _, body = git("show", "-s", "--format=%B", commit).strip().partition("\n")
    files = git("show", "--format=", "--name-only", commit).split("\n")
    seen = [f for f in files if f and not f.startswith(UNSEEN) and f not in UNSEEN_FILES and "_tests." not in f]
    if not seen or re.fullmatch(r"Blood Drive \d+\.\d+\.\d+", subject):
        return None
    return subject, points(body)


def notes(tag):
    tags = [t for t in git("tag", "--merged", tag, "--sort=-v:refname", "v*").split() if t != tag]
    since = f"{tags[0]}..{tag}" if tags else tag
    entries = [e for c in git("rev-list", "--no-merges", since).split() if (e := entry(c))]
    out = []
    for heading, fixed in (("New", False), ("Fixed", True)):
        group = [e for e in entries if bool(re.match(r"fix(es|ed)?\b", e[0], re.I)) == fixed]
        if group:
            out.append(f"## {heading}")
        for subject, lines in group:
            out.append("\n".join([f"**{subject}**", *([""] if lines else []), *(f"- {p}" for p in lines)]))
    if not entries:
        out.append("Small improvements under the hood.")
    out.append("## Get it")
    out.append("Already have Blood Drive? Open its settings, choose **About**, and press **Update**.\n\n"
               f"New here? Follow the [install steps]({REPO}#install).")
    if tags:
        out.append(f"[Every change since {tags[0]}]({REPO}/compare/{tags[0]}...{tag})")
    return "\n\n".join(out) + "\n"


sys.stdout.reconfigure(encoding="utf-8", newline="\n")
print(notes(sys.argv[1]), end="")
