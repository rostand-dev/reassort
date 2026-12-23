#!/usr/bin/env python3
"""La commande de vérification unique du dépôt, en local comme en CI."""
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHANGES = os.path.join(ROOT, "changes")
MODELS = os.path.join(CHANGES, "_modeles")
SECRETS = re.compile(
    r"ghp_[A-Za-z0-9]{36}|github_pat_[A-Za-z0-9_]{60,}|sk-ant-[A-Za-z0-9_-]{20,}"
    r"|AKIA[0-9A-Z]{16}|EAA[A-Za-z0-9]{60,}|-----BEGIN [A-Z ]*PRIVATE KEY-----"
)


def headings(path):
    with open(path, encoding="utf-8") as file:
        return [line.strip() for line in file if line.startswith("## ")]


def check_changes():
    for name in sorted(os.listdir(CHANGES)):
        folder = os.path.join(CHANGES, name)
        if name == "_modeles" or not os.path.isdir(folder):
            continue
        if not re.fullmatch(r"\d{4}-[a-z0-9]+(-[a-z0-9]+)*", name):
            yield f"changes/{name} : le nom doit suivre NNNN-sujet-court"
        present = [f for f in ("intent.md", "spec.md", "plan.md") if os.path.exists(os.path.join(folder, f))]
        for needed, file in (("intent.md", "spec.md"), ("spec.md", "plan.md")):
            if file in present and needed not in present:
                yield f"changes/{name} : {file} existe sans {needed}"
        if not present:
            yield f"changes/{name} : aucun intent.md"
        for file in present:
            found = headings(os.path.join(folder, file))
            for heading in headings(os.path.join(MODELS, file)):
                if not any(h.lower().startswith(heading.lower().split(" / ")[0]) for h in found):
                    yield f"changes/{name}/{file} : section « {heading[3:]} » absente"


def check_secrets():
    listing = subprocess.run(
        ["git", "-C", ROOT, "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
        capture_output=True, text=True, check=True,
    ).stdout
    for path in filter(None, listing.split("\0")):
        base = os.path.basename(path)
        if base == ".env" or (base.startswith(".env.") and base != ".env.example"):
            yield f"{path} : fichier de secrets dans le dépôt"
        full = os.path.join(ROOT, path)
        if os.path.isfile(full):
            with open(full, encoding="utf-8", errors="ignore") as file:
                if SECRETS.search(file.read()):
                    yield f"{path} : contient ce qui ressemble à un secret"


def check_tests():
    result = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", "tests"], cwd=ROOT, capture_output=True, text=True)
    if result.returncode:
        yield "tests en échec :\n" + result.stderr


def main():
    failed = False
    for label, check in (("Dossiers de changement", check_changes), ("Secrets", check_secrets), ("Tests des garde-fous", check_tests)):
        problems = list(check())
        print(f"{'ÉCHEC' if problems else 'OK'}  {label}")
        for problem in problems:
            print(f"  - {problem}")
        failed = failed or bool(problems)
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
