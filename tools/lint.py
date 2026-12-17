"""Lint stage (Level 8 Deployer): the same quick checks on every push, here and in CI. Plain Python, nothing to install.
Rules: the file compiles, no tab indents, no spaces at line ends, no debugger stops left in, no line over 300 characters.
Usage: python tools/lint.py [folder ...]   (default: app tests tools partner). Exit 1 when a problem is found."""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STOP = "break" + "point("          # written in two parts so this file does not flag itself
MAX = 300


def check_text(path, src):
    """The problems of one file as (path, line, rule) rows."""
    out = []
    try:
        compile(src, path, "exec")
    except SyntaxError as e:
        out.append((path, e.lineno or 0, "does not compile"))
    for no, line in enumerate(src.splitlines(), 1):
        if re.match(r"^ *\t", line):
            out.append((path, no, "tab indent"))
        if line != line.rstrip():
            out.append((path, no, "space at line end"))
        if STOP in line and not line.lstrip().startswith("#"):
            out.append((path, no, "debugger stop left in"))
        if len(line) > MAX:
            out.append((path, no, f"line over {MAX} characters"))
    return out


def lint(folders=("app", "tests", "tools", "partner"), root=ROOT):
    files, problems = 0, []
    for top in folders:
        base = os.path.join(root, top)
        for d, dirs, names in os.walk(base):
            dirs[:] = sorted(x for x in dirs if x != "__pycache__")
            for n in sorted(names):
                if n.endswith(".py"):
                    p = os.path.join(d, n); files += 1
                    problems += check_text(os.path.relpath(p, root), open(p, encoding="utf-8").read())
    return files, problems


if __name__ == "__main__":
    n, probs = lint(sys.argv[1:] or ("app", "tests", "tools", "partner"))
    for p, no, rule in probs:
        print(f"{p}:{no}: {rule}")
    print(f"lint: {n} files checked, {len(probs)} problems")
    sys.exit(1 if probs else 0)
