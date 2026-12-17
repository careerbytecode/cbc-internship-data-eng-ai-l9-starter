"""Settings from the environment (never in the code): PARTNER_URL, PARTNER_TOKEN and WEBHOOK_SECRET. Read at call time, so a
new value needs no code change. On your free host, set them in the host's Environment page."""
import os

NAMES = ("PARTNER_URL", "PARTNER_TOKEN", "WEBHOOK_SECRET")


def get(name, default=""):
    return os.environ.get(name, default)


def missing():
    """The settings that are not set yet (names only, never values)."""
    return [n for n in NAMES if not os.environ.get(n)]
