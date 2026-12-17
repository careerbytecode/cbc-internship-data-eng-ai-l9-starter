"""Pair feature (you drive, Asha navigates): GET /api/version says the app version and how many feature routes it has."""
import app

METHOD, PATH, NEED_KEY = "GET", "/api/version", False


def handle(ctx, query, body):
    return 200, {"version": app.VERSION, "features": len(ctx["routes"])}, "application/json"
