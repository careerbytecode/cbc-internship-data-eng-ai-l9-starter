"""Run version 2 for real on your laptop or a free host: python -m app.serve2 (PORT and APP_KEY come from the environment)."""
import os
from wsgiref.simple_server import make_server

from app.serve import Quiet
from app.v2 import make_app2


def server(port=None, **kw):
    port = int(port if port is not None else os.environ.get("PORT", "8000"))
    return make_server("0.0.0.0", port, make_app2(**kw), handler_class=Quiet)


if __name__ == "__main__":
    if not os.environ.get("APP_KEY"):
        print("Set APP_KEY first, for example: APP_KEY=cbk_... python -m app.serve2")
    os.makedirs("data", exist_ok=True)
    s = server(); print(f"Open http://localhost:{s.server_port}/  (Ctrl+C stops it)"); s.serve_forever()
