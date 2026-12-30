# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

A Prometheus exporter for gpsd (GPS daemon). Single-file Python application (`gpsd_exporter.py`) that connects to gpsd's TCP port and exposes GPS metrics for Prometheus scraping.

## Build & Run Commands

```bash
# Build gps Python module from gpsd source (required for local development)
make all

# Run the exporter locally
python3 gpsd_exporter.py -H localhost -p 2947

# Syntax check (used in CI)
python -m py_compile gpsd_exporter.py

# Docker build
docker build -t gpsd-prometheus-exporter .
docker compose up -d

# Test metrics endpoint
curl -s localhost:9015/metrics
```

## Architecture

### Core Flow
1. `main()` → Parse args → Init Prometheus metrics → Start HTTP server on port 9015 → Enter retry loop
2. `loop_connection()` → Connect to gpsd TCP socket → Call `getPositionData()` continuously
3. `getPositionData()` → Read JSON messages from gpsd → Route to handlers by message type
4. Message handlers (`VERSION`, `PPS`, `DEVICES`, `SKY`, `TPV`) → Update Prometheus metrics

### Key Components

**SatCollector** - Custom Prometheus collector for per-satellite metrics. Uses a queue to buffer satellite data between Prometheus scrapes. Handles GPS receivers that may not report all fields (svid, gnssid).

**Optional Features:**
- Satellite monitoring (default on, `-S` to disable)
- Geographic offset tracking (`--offset-from-geopoint`) - compares position to fixed reference
- PPS histogram (`--pps-histogram`) - records clock offset from PPS signals in nanoseconds

### Design Patterns

- **Exponential backoff retry**: Connection failures trigger retry with backoff (10s initial, 5min max)
- **Graceful degradation**: Missing fields use `.get()` with defaults; continues on individual message failures
- **Privilege dropping**: Docker image runs as `nobody` (`USER` in Dockerfile); when started as root outside Docker, the exporter switches to nobody:nogroup after connecting to gpsd
- **Thread-safe queue**: Satellite data queued from reader, consumed on `/metrics` scrape

## Networking

- **IPv6**: Exporter binds to `::` (dual-stack) by default via `-L`/`--listen-address` CLI option and `LISTEN_ADDRESS` env var. Accepts both IPv4 and IPv6.
- **gpsd client**: Uses `socket.getaddrinfo()`, supports IPv4 and IPv6 hosts natively.
- **Docker (Linux)**: Uses host networking (default in docker-compose.yml). IPv6 works automatically.
- **Docker (macOS/Windows)**: Requires bridge networking with `docker-compose.override.yml` (copy from `.example`). IPv6 requires enabling `"ipv6": true` in Docker daemon config.

## Dependencies

- `prometheus-client` - Metrics library
- `gps` - Vendored in `./gps/` directory, built from gpsd source via Makefile
- Requires gpsd >= 3.18

## Adding CLI Arguments

When adding a new CLI argument, update all of these:
1. `gpsd_exporter.py` — add `parser.add_argument()` and use in code
2. `entrypoint.sh` — map env var to CLI flag
3. `docker-compose.yml` — add env var with default
4. `docker-compose.build.yml` — same
5. `README.md` — update CLI help output
6. `README_DOCKER.md` — update env var table, compose snippets, and `.env` example

## CI/CD

GitHub Actions workflow (`.github/workflows/docker-publish.yml`):
1. Builds gps module once (shared across platforms), from gpsd pinned by `GPSD_VERSION` + `GPSD_COMMIT`
2. Runs syntax check, import smoke test, unit tests (`python3 -m unittest discover -s tests`), and an integration test (`tests/fake_gpsd.py` feeds canned gpsd JSON, `tests/check_metrics.py` asserts on `/metrics`)
3. Builds an amd64 image, runs the same integration test against the container, and gates on Trivy (fixable CRITICAL/HIGH)
4. Builds multi-platform Docker images (7 architectures) and pushes to ghcr.io (not for PRs)
5. Full Trivy scan of the pushed image (amd64, arm64, arm/v7, arm/v6), uploaded to the Security tab. Report only: Alpine's ARM mirrors lag amd64
6. Weekly scheduled run (or dispatch with `rebuild_release=true`) rebuilds the latest release tag to pick up base-image fixes

`.github/workflows/auto-release.yml` runs daily. If every commit since the last tag is from Dependabot, it runs `.github/scripts/auto-release.sh`: patch bump, `RELEASE_NOTES.md` entry, and a GitHub-signed commit and tag created through the API with the release GitHub App token (`vars.RELEASE_APP_CLIENT_ID` and `secrets.RELEASE_APP_PRIVATE_KEY` in the `release` environment, which only `master` may use). The App is a bypass actor on the master ruleset. Otherwise it runs `apk list -u` in the latest release image on every platform and dispatches a rebuild when anything is upgradable. Commits by anyone other than Dependabot block the automatic release unless they only touch `.github/`, `tests/` or `*.md`; release those by hand.

Dependabot (`.github/dependabot.yml`) checks the base image daily and pip/Actions weekly with a 5-day cooldown. `.github/workflows/dependabot-automerge.yml` enables auto-merge for base-image digest/patch/minor bumps (including new Python minor versions) and pip/Actions patch/minor bumps; anything else is labelled `dependencies: manual review`. A ruleset on `master` requires the `test` and `build-and-push` checks, so auto-merge only fires once they pass. When renaming those jobs, update the ruleset too.

Run the integration test locally:

```bash
python3 tests/fake_gpsd.py --port 29470 &
PYTHONPATH=. python3 gpsd_exporter.py -H 127.0.0.1 -p 29470 -E 29015 --pps-histogram --offset-from-geopoint --geopoint-lat 52 --geopoint-lon 5 &
python3 tests/check_metrics.py --url http://127.0.0.1:29015/metrics
```

`.github/workflows/gpsd-version-check.yml` opens an issue weekly when a newer gpsd release exists. When bumping gpsd, update `GPSD_VERSION`/`GPSD_COMMIT` in both `Makefile` and `docker-publish.yml`.

## Release Process

1. Bump `__version__` and `__updated__` in `gpsd_exporter.py`
2. Update `RELEASE_NOTES.md`; the entry must start with `## What's New in x.y.z`, as `release-notes.yml` publishes it as the GitHub release page
3. Commit and push to master
4. Create annotated tag: `git tag -a v1.x.x -m "..."`
5. Push tag: `git push origin v1.x.x`
6. CI/CD automatically builds Docker images and creates a GitHub Release
