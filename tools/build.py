"""Build stage (Level 8 Deployer): build ONCE, deploy the same build everywhere. Copies only what the server needs into
dist/app-v<VERSION>/ and writes MANIFEST.json with a SHA-256 for every file, so anyone can prove the build was not changed.
Usage: python tools/build.py. No tests, no data, no .env go into a build."""
import hashlib
import json
import os
import re
import shutil
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIRS = ("app", "partner")
EXTRA = ("Dockerfile", ".dockerignore", "render.yaml", ".env.example", "openapi.json", "CHANGELOG.md", "requirements.txt")


def version(root=ROOT):
    return re.search(r'VERSION = "([^"]+)"', open(os.path.join(root, "app", "__init__.py"), encoding="utf-8").read())[1]


def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def pick(root=ROOT):
    """The files a build holds (relative paths, sorted): app/, partner/, the data files at the top and the deploy files."""
    out = []
    for top in DIRS:
        for d, dirs, names in os.walk(os.path.join(root, top)):
            dirs[:] = sorted(x for x in dirs if x != "__pycache__")
            out += [os.path.relpath(os.path.join(d, n), root) for n in names if not n.endswith(".pyc")]
    out += [n for n in os.listdir(root) if n.endswith(".py") and os.path.isfile(os.path.join(root, n))]
    out += [n for n in EXTRA if os.path.isfile(os.path.join(root, n))]
    return sorted(p.replace(os.sep, "/") for p in out)


def build(root=ROOT, out=None):
    ver = version(root)
    out = out or os.path.join(root, "dist", f"app-v{ver}")
    if os.path.exists(out):
        shutil.rmtree(out)
    man = {}
    for rel in pick(root):
        dst = os.path.join(out, rel); os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copyfile(os.path.join(root, rel), dst); man[rel] = sha(dst)
    json.dump({"version": ver, "files": man}, open(os.path.join(out, "MANIFEST.json"), "w"), indent=1, sort_keys=True)
    return out, ver, man


def verify(out):
    """Files whose SHA-256 no longer matches MANIFEST.json (an empty list = the build is exactly what was built)."""
    man = json.load(open(os.path.join(out, "MANIFEST.json")))["files"]
    return [rel for rel, h in man.items() if not os.path.isfile(os.path.join(out, rel)) or sha(os.path.join(out, rel)) != h]


if __name__ == "__main__":
    out, ver, man = build()
    bad = verify(out)
    print(f"build: {os.path.relpath(out, ROOT)} (v{ver}), {len(man)} files, manifest {'verified' if not bad else 'BROKEN: ' + ', '.join(bad)}")
    sys.exit(1 if bad else 0)
