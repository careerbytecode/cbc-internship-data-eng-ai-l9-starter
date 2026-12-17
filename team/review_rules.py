"""The 5 review rules your team agreed (CONTRIBUTING.md). review(text) gives one line per problem: (rule, line number, the line)."""
import re

RULES = [
    ("R1 every feature file starts with a docstring that says what it does", None),
    ("R2 no print() in app code (it logs instead)", re.compile(r"^\s*print\(")),
    ("R3 no SQL built from text: only ? parameters", re.compile(r"""f["']\s*(SELECT|INSERT|UPDATE|DELETE)""", re.I)),
    ("R4 no error text sent to users (no str(e))", re.compile(r"str\(e\)|\{e\}")),
    ("R5 every number from the user is checked and capped", None),
]


def review(text):
    lines = text.splitlines(); out = []
    if not text.lstrip().startswith(('"""', "'''")):
        out.append((RULES[0][0], 1, lines[0] if lines else ""))
    for rule, rx in RULES[1:4]:
        for i, l in enumerate(lines, 1):
            if rx.search(l):
                out.append((rule, i, l.strip()))
    if "query.get(" in text and not re.search(r"int\(query\.get", text):
        i = next(i for i, l in enumerate(lines, 1) if "query.get(" in l)
        out.append((RULES[4][0], i, lines[i - 1].strip()))
    elif "query.get(" in text and not re.search(r"MAX_|<=\s*\d|>\s*\d", text):
        out.append((RULES[4][0], 1, "no cap on the numbers"))
    return out


TEST_RULES = [
    ("T1 every test checks something (self.assert...)", None),
    ("T2 no test that always passes (assertTrue(True))", re.compile(r"assertTrue\(True\)")),
    ("T3 no sleep in tests (slow and flaky)", re.compile(r"time\.sleep\(")),
    ("T4 no shared app made at import time (tests must not depend on each other)", re.compile(r"^APP\s*=")),
]


def review_tests(text):
    out = []; lines = text.splitlines()
    for m in re.finditer(r"def (test_\w+)\(self\):\n((?:        .*\n?)+)", text):
        if "self.assert" not in m.group(2):
            out.append((TEST_RULES[0][0], text[:m.start()].count("\n") + 1, "def " + m.group(1)))
    for rule, rx in TEST_RULES[1:]:
        for i, l in enumerate(lines, 1):
            if rx.search(l):
                out.append((rule, i, l.strip()))
    return out
