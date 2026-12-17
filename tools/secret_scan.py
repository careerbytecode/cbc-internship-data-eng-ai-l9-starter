"""Secret scan (Level 8 Deployer): stops a push that carries a real key. Looks for GitHub tokens, OpenAI-style keys, AWS keys,
private keys, Slack tokens and password = "..." lines. Skips folders that never go to git (data, dist, deploy_area, .git).
Usage: python tools/secret_scan.py [folder]. Exit 1 when it finds one."""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIP = {".git", "data", "dist", "deploy_area", "__pycache__", "node_modules"}
PATTERNS = [("GitHub token", r"gh[pousr]_[A-Za-z0-9]{30,}"), ("API key (sk-)", r"\bsk-[A-Za-z0-9]{20,}"), ("AWS key", r"\bAKIA[0-9A-Z]{16}\b"),
            ("private key", r"-----BEGIN [A-Z ]*PRIVATE KEY-----"), ("Slack token", r"xox[abprs]-[A-Za-z0-9-]{10,}"),
            ("password in code", r"(?i)\b(password|passwd|api_key|secret_key)\s*[:=]\s*['\"][^'\"\s]{8,}['\"]")]


def scan(top=ROOT):
    """[(file, line, kind)] for every secret found under top."""
    found = []
    for d, dirs, names in os.walk(top):
        dirs[:] = sorted(x for x in dirs if x not in SKIP)
        for n in sorted(names):
            p = os.path.join(d, n)
            try:
                text = open(p, encoding="utf-8").read()
            except (UnicodeDecodeError, OSError):
                continue
            for no, line in enumerate(text.splitlines(), 1):
                for kind, rx in PATTERNS:
                    if re.search(rx, line):
                        found.append((os.path.relpath(p, top), no, kind))
    return found


if __name__ == "__main__":
    f = scan(sys.argv[1] if len(sys.argv) > 1 else ROOT)
    for p, no, kind in f:
        print(f"{p}:{no}: {kind}")
    print(f"secret scan: {len(f)} secrets found")
    sys.exit(1 if f else 0)
