# Changelog

## v2.3 (Level 8 Deployer)
### Added
- CI on every push: lint, secret scan, tests on 3 Python versions (.github/workflows/ci.yml)
- CD on a v* tag: build, deploy hook, live /ready check (.github/workflows/deploy.yml)
- tools/build.py (SHA-256 manifest), tools/migrate.py, tools/deploy.py (health gate), tools/rollback.py
- deploy/dev, staging, prod .env.example (names only)
### Settings
- GitHub secret DEPLOY_HOOK_URL, variable LIVE_URL

## v2.2 (Level 7 Integrator)
### Added
- Partner client (app/partner.py): timeout, retries with backoff, 429 waits, Idempotency-Key, ETag cache
- POST /hooks/partner: signed webhooks, each event once
- GET /ready: database + settings check
- openapi.json, Dockerfile, render.yaml
### Settings
- PARTNER_URL, PARTNER_TOKEN, WEBHOOK_SECRET from the environment

## v2.1 (Level 6 Team Player)
- GET /api/range and GET /api/version, 4 team tests, CI, every change reviewed in a PR.

## v2.0 (Level 5 Builder)
- 6 customer features (export, search, stats, batch, answer, docs), each accepted.

## v1.1 (Level 4 Problem Solver)
- 8 bugs from user reports fixed, each proven by its report.

## v1.0
- The Level 3 mini app.
