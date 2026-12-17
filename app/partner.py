"""The partner client: every call to the partner API goes through here. A timeout on every call, retries with backoff on 503 and
network errors, waits when the partner says 429 (Retry-After), an Idempotency-Key so a retry never sends twice, and an ETag cache."""
import json
import time
import urllib.error
import urllib.request

from app import config

TIMEOUT = 2.0          # seconds: never wait forever for a partner
TRIES = 4              # 1 call + 3 retries
BASE_WAIT = 0.05       # seconds, doubles each retry: 0.05, 0.1, 0.2
STATS = {"retries": 0, "waits": 0}
_CACHE = {}


def _call(method, path, body=None, headers=None):
    data = json.dumps(body).encode() if body is not None else None
    h = {"Authorization": "Bearer " + config.get("PARTNER_TOKEN"), "Content-Type": "application/json"}
    h.update(headers or {})
    req = urllib.request.Request(config.get("PARTNER_URL").rstrip("/") + path, data=data, headers=h, method=method)
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
            return r.status, dict(r.headers), r.read()
    except urllib.error.HTTPError as e:
        return e.code, dict(e.headers), e.read()


def send_notice(text, key=None):
    """Send one notice. Returns the partner's id, or None after the last try."""
    for n in range(TRIES):
        try:
            st, h, raw = _call("POST", "/v1/notify", {"text": text}, {"Idempotency-Key": key} if key else None)
        except (urllib.error.URLError, TimeoutError, OSError):
            st, h, raw = 599, {}, b""
        if st == 200:
            return json.loads(raw)["id"]
        if st == 429:
            STATS["waits"] += 1; time.sleep(float(h.get("Retry-After", "1"))); continue
        if st >= 500 and n < TRIES - 1:
            STATS["retries"] += 1; time.sleep(BASE_WAIT * 2 ** n); continue
        return None
    return None


def get_rates():
    """GET /v1/rates with the ETag cache: an unchanged answer comes back as 304 and the cached copy is used."""
    h = {"If-None-Match": _CACHE["etag"]} if "etag" in _CACHE else {}
    st, hd, raw = _call("GET", "/v1/rates", None, h)
    if st == 304:
        return _CACHE["body"], "cache"
    if st == 200:
        _CACHE.update(etag=hd.get("ETag", ""), body=json.loads(raw))
        return _CACHE["body"], "partner"
    return None, f"error {st}"
