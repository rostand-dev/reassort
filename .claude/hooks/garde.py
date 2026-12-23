#!/usr/bin/env python3
"""Bloque les actions interdites aux agents, avant leur exécution.

Ce contrôle arrête les erreurs courantes. Il ne remplace pas la protection de
`main` sur GitHub, qui reste la barrière qu'un agent ne peut pas franchir.
Code de sortie 2 : action refusée, et la raison est donnée à l'agent.
"""
import json
import os
import re
import shlex
import subprocess
import sys

PROTECTED = (".claude/", ".github/", "CLAUDE.md", "scripts/verifier.py", "scripts/jeton-github.mjs", "tests/test_garde.py")
SEPARATORS = {"&&", "||", ";", "|", "&", "(", ")"}


def is_secret(path):
    name = os.path.basename(path)
    return (name == ".env" or name.startswith(".env.")) and name != ".env.example"


def is_protected(path, root):
    full = os.path.realpath(os.path.join(root, path))
    rel = os.path.relpath(full, os.path.realpath(root))
    return any(rel == p or (p.endswith("/") and (rel + "/").startswith(p)) for p in PROTECTED)


def commands(line):
    lexer = shlex.shlex(line.replace("\n", " ; "), posix=True, punctuation_chars=";&|()<>")
    lexer.whitespace_split = True
    lexer.commenters = ""
    current = []
    for word in lexer:
        if word in SEPARATORS:
            if current:
                yield current
            current = []
        else:
            current.append(word)
    if current:
        yield current


def current_branch(root):
    out = subprocess.run(["git", "-C", root, "branch", "--show-current"], capture_output=True, text=True)
    return out.stdout.strip()


def check_git(words, root):
    args = words[1:]
    while args and args[0].startswith("-"):
        args = args[2:] if args[0] in ("-C", "-c") else args[1:]
    if not args:
        return None
    if "--no-verify" in args:
        return "`--no-verify` saute les contrôles."
    if args[0] != "push":
        return None
    if any(a in ("-f", "--mirror", "--all") or a.startswith("--force") or a.startswith("+") for a in args[1:]):
        return "les envois forcés ou globaux sont interdits."
    refs = [a for a in args[1:] if not a.startswith("-")][1:]
    targets = [r.split(":")[-1].removeprefix("refs/heads/") for r in refs]
    if not targets or "HEAD" in targets:
        targets.append(current_branch(root))
    if any(t in ("main", "master") for t in targets):
        return "on n'envoie jamais directement sur `main` : crée une branche et une PR."
    return None


def check_bash(line, root):
    try:
        parsed = list(commands(line))
    except ValueError:
        parsed = [line.split()]
    for words in parsed:
        while words and (re.match(r"^\w+=", words[0]) or words[0] in ("sudo", "env", "command")):
            words = words[1:]
        if not words:
            continue
        name = os.path.basename(words[0])
        if name in ("bash", "sh") and "-c" in words[:-1]:
            reason = check_bash(words[words.index("-c") + 1], root)
            if reason:
                return reason
        if name == "git":
            reason = check_git(words, root)
            if reason:
                return reason
        if name == "gh":
            if words[1:3] == ["pr", "merge"] or (words[1:2] == ["api"] and re.search(r"/merges?\b|mergePullRequest", " ".join(words))):
                return "seul un humain fusionne une PR."
        if any(is_secret(w) for w in words[1:]):
            return "les fichiers de secrets ne se lisent pas et ne s'écrivent pas."
        writes = name in ("rm", "mv", "cp", "tee", "truncate", "patch") or (name == "sed" and any(w.startswith("-i") for w in words))
        redirected = [words[i + 1] for i, w in enumerate(words[:-1]) if w in (">", ">>")]
        candidates = redirected + ([w for w in words[1:] if not w.startswith("-")] if writes else [])
        if any(is_protected(w, root) for w in candidates):
            return "ce fichier de garde-fou change seulement par une PR humaine."
    return None


def check(event):
    root = os.environ.get("CLAUDE_PROJECT_DIR") or event.get("cwd") or os.getcwd()
    data = event.get("tool_input") or {}
    if event.get("tool_name") == "Bash":
        return check_bash(data.get("command", ""), root)
    path = data.get("file_path") or data.get("notebook_path") or data.get("path") or ""
    if path and is_secret(path):
        return "les fichiers de secrets ne se lisent pas et ne s'écrivent pas."
    if path and event.get("tool_name") not in ("Read", "Grep") and is_protected(path, root):
        return "ce fichier de garde-fou change seulement par une PR humaine."
    return None


def main():
    try:
        reason = check(json.load(sys.stdin))
    except Exception as error:  # un garde en panne doit bloquer, pas laisser passer
        reason = f"le garde-fou est en panne ({type(error).__name__}). Signale-le dans la tâche."
    if reason:
        print(f"Action refusée : {reason}", file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main()
