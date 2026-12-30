----------------------------------------
## What's New in 1.1.25

### Bug Fixes

- Fix the `--offset-from-geopoint` x/y histograms (#68). `gpsd_geo_bearing_x_histogram` and `gpsd_geo_bearing_y_histogram` were swapped, and both had the wrong sign. x is now the east/west offset (east positive) and y the north/south offset (north positive).

**Values change on upgrade.** Metric names stay the same, but history recorded before the upgrade is still swapped and inverted. Remove any compensation for this from your queries and dashboards. `gpsd_geo_offset_m_histogram` (total distance) is not affected, and the bundled Grafana dashboard needs no change.

### Testing

- CI runs the unit tests, and the integration test now checks the x/y offset values.

### Credits

- Thanks to [@xmacg198620](https://github.com/xmacg198620) for finding and reporting the swapped and inverted x/y offsets, and for contributing the fix and its unit tests (#68).

### Docker Image

```bash
ghcr.io/brendanbank/gpsd-prometheus-exporter:1.1.25
```

----------------------------------------
## What's New in 1.1.24

Automated release of dependency updates merged by Dependabot.

### Changes since v1.1.23

- Bump prometheus-client (#67)

### Docker Image

```bash
ghcr.io/brendanbank/gpsd-prometheus-exporter:1.1.24
```

----------------------------------------
## What's New in 1.1.23

Automated release of dependency updates merged by Dependabot.

### Changes since v1.1.22

- Bump python (#64)
- Bump prometheus-client (#65)
- Bump github/codeql-action/upload-sarif (#66)
- Merge pull request #63 from brendanbank/automerge-python-minor
- Auto-merge base-image minor bumps, including new Python versions

### Docker Image

```bash
ghcr.io/brendanbank/gpsd-prometheus-exporter:1.1.23
```

----------------------------------------
## What's New in 1.1.22

Automated release of dependency updates merged by Dependabot.

### Changes since v1.1.21

- Let CI, test and doc commits through the auto-release (#62)
- Release Dependabot updates and refresh stale images daily (#61)
- Bump github/codeql-action/upload-sarif (#60)

### Docker Image

```bash
ghcr.io/brendanbank/gpsd-prometheus-exporter:1.1.22
```

----------------------------------------
## What's New in 1.1.21

### Highlights

- **Security**: Images now get current Alpine packages. The CI build cache had been replaying an old `apk upgrade` layer, so earlier images, including the weekly rebuilds, shipped busybox and sqlite with HIGH CVEs that already had fixes.

### Changes since v1.1.20

- Dockerfile: `APK_UPGRADE_DATE` build-arg rebuilds the OS package upgrade layer at least daily
- CI: integration test against a fake gpsd, run on the exporter and on the built image
- CI: Dependabot checks the base image daily; pip and Actions updates wait out a 5-day cooldown
- CI: safe Dependabot updates (base-image digest/patch, pip/Actions patch/minor) are auto-merged once required checks pass

Note: on the ARM images, Alpine had not yet published the busybox fix at release time. The weekly rebuild picks it up once Alpine publishes it.

### Docker Image

```bash
ghcr.io/brendanbank/gpsd-prometheus-exporter:1.1.21
```

----------------------------------------
## What's New in 1.1.20

### Highlights

- **Security**: The container now runs as `nobody` instead of root. The image is pinned and rebuilt weekly, and it has 0 fixable CRITICAL/HIGH CVEs. v1.1.19 had 2 critical and 33 high.
- **gpsd 3.28**: The gps module is now built from gpsd 3.28 (was 3.26.1)
- **Bug Fix**: The default `GEOPOINT_LAT`/`GEOPOINT_LON` values were swapped, which put the reference point in Antarctica
- **Bug Fix**: PPS observations were counted twice when gpsd sent a line the client could not parse

### Changes since v1.1.19

- Docker image runs as `nobody:nogroup` (`USER` in Dockerfile)
- Base image pinned by digest; `prometheus-client` pinned via `requirements.txt` (0.26.0)
- Alpine packages upgraded at build time; pip removed from the runtime image
- `entrypoint.sh`: env values passed as single quoted arguments; `exec` the exporter so it is PID 1 and receives SIGTERM
- Fix swapped default `GEOPOINT_LAT`/`GEOPOINT_LON` in the Dockerfile, compose files, docs and `gpsd_exporter.defaults`. If you rely on the defaults, the geo-offset histograms will change.
- Skip unparsed/repeated messages from `gps.next()` so the PPS histogram doesn't double-count
- Build gps module from gpsd 3.28, verified against a pinned commit
- CI: least-privilege workflow tokens, all actions pinned to commit SHAs, Trivy gate before push, no image pushes from PRs, SBOM and provenance attestations
- CI: weekly scheduled rebuild of the latest release to pick up base-image security fixes
- CI: weekly check that opens an issue when a newer gpsd release is available
- Release notes workflow: hardened against script injection; uses `gh release` instead of the archived `actions/create-release`

### Docker Image

The Docker image is available at:
```bash
ghcr.io/brendanbank/gpsd-prometheus-exporter:1.1.20
```

### Usage

```bash
docker run -d \
  --name gpsd-exporter \
  --network host \
  -e GPSD_HOST=localhost \
  ghcr.io/brendanbank/gpsd-prometheus-exporter:1.1.20
```

### Multi-Platform Support

This release includes Docker images for 7 architectures:
- **linux/amd64**: Intel/AMD 64-bit processors
- **linux/arm64**: Apple Silicon, modern ARM64 servers
- **linux/arm/v7**: Raspberry Pi 3/4, modern ARM devices
- **linux/arm/v6**: Raspberry Pi Zero/1, older ARM devices
- **linux/386**: 32-bit Intel/AMD processors
- **linux/ppc64le**: IBM POWER processors
- **linux/s390x**: IBM Z mainframes

Docker will automatically select the correct image for your platform.

----------------------------------------
## What's New in 1.1.19

### Highlights

- **Bug Fix**: Fix global socket timeout affecting Prometheus HTTP server
- **Alpine Migration**: Switch Docker base image from `python:3.13-slim` to `python:3.14-alpine`
- **Dependency Management**: Enable Dependabot and bump `prometheus-client` to 0.24.1
- **Licensing**: Include GPSD COPYING license file in the Docker image's gps module directory

### Changes since v1.1.18

- Fix global socket timeout affecting Prometheus HTTP server (#50)
- Switch Docker base image from `python:3.13-slim` to `python:3.14-alpine`
- Bump `prometheus-client` from 0.19.0 to 0.24.1
- Enable Dependabot for GitHub Actions, pip, and Docker
- Group dependabot updates into combined PRs per ecosystem
- Bump `docker/build-push-action` 5 → 6
- Bump `actions/setup-python` 4 → 6, `actions/download-artifact` 4 → 7, `actions/upload-artifact` 4 → 6, `actions/checkout` 4 → 6
- Include GPSD COPYING license file in the Docker image's gps module directory

### Docker Image

The Docker image is available at:
```bash
ghcr.io/brendanbank/gpsd-prometheus-exporter:1.1.19
```

### Usage

```bash
docker run -d \
  --name gpsd-exporter \
  --network host \
  -e GPSD_HOST=localhost \
  ghcr.io/brendanbank/gpsd-prometheus-exporter:1.1.19
```

### Multi-Platform Support

This release includes Docker images for 7 architectures:
- **linux/amd64**: Intel/AMD 64-bit processors
- **linux/arm64**: Apple Silicon, modern ARM64 servers
- **linux/arm/v7**: Raspberry Pi 3/4, modern ARM devices
- **linux/arm/v6**: Raspberry Pi Zero/1, older ARM devices
- **linux/386**: 32-bit Intel/AMD processors
- **linux/ppc64le**: IBM POWER processors
- **linux/s390x**: IBM Z mainframes

Docker will automatically select the correct image for your platform.

----------------------------------------
## What's New in 1.1.18

### Highlights

- **Security Fixes**: Upgrade Docker base image to `python:3.13-slim`, resolving CVEs in glibc, util-linux, pip, sqlite, tar, and sysvinit
- **CI/CD Maintenance**: Update CodeQL Action from v3 to v4 ahead of v3 deprecation

### Changes since v1.1.17

- Upgrade Docker base image from `python:3.12-slim` to `python:3.13-slim` to fix Trivy security alerts
- Update `github/codeql-action/upload-sarif` from v3 to v4
- Update CLAUDE.md project guide

### Docker Image

The Docker image is available at:
```bash
ghcr.io/brendanbank/gpsd-prometheus-exporter:1.1.18
```

### Usage

```bash
docker run -d \
  --name gpsd-exporter \
  --network host \
  -e GPSD_HOST=localhost \
  ghcr.io/brendanbank/gpsd-prometheus-exporter:1.1.18
```

### Multi-Platform Support

This release includes Docker images for 7 architectures:
- **linux/amd64**: Intel/AMD 64-bit processors
- **linux/arm64**: Apple Silicon, modern ARM64 servers
- **linux/arm/v7**: Raspberry Pi 3/4, modern ARM devices
- **linux/arm/v6**: Raspberry Pi Zero/1, older ARM devices
- **linux/386**: 32-bit Intel/AMD processors
- **linux/ppc64le**: IBM POWER processors
- **linux/s390x**: IBM Z mainframes

Docker will automatically select the correct image for your platform.

----------------------------------------
## What's New in 1.1.17

### Highlights

- **IPv6 Support**: The exporter now binds to `::` (dual-stack) by default, accepting both IPv4 and IPv6 connections (#36)
- **Code Quality**: Improved code style consistency and removed unused code

### Changes since v1.1.16

- Add IPv6 support for the exporter HTTP server (#37)
  - New `-L`/`--listen-address` CLI option (default: `::`)
  - New `LISTEN_ADDRESS` environment variable for Docker
  - Updated Docker Compose files and entrypoint
  - Documentation for enabling IPv6 in Docker bridge networking
- Improve code style consistency in gpsd_exporter.py (#35)
- Fix typos and remove unused code in gpsd_exporter.py
- Add CLAUDE.md project guide
- Update documentation and remove unused files

### Docker Image

The Docker image is available at:
```bash
ghcr.io/brendanbank/gpsd-prometheus-exporter:1.1.17
```

### Usage

```bash
docker run -d \
  --name gpsd-exporter \
  --network host \
  -e GPSD_HOST=localhost \
  ghcr.io/brendanbank/gpsd-prometheus-exporter:1.1.17
```

### Multi-Platform Support

This release includes Docker images for 7 architectures:
- **linux/amd64**: Intel/AMD 64-bit processors
- **linux/arm64**: Apple Silicon, modern ARM64 servers
- **linux/arm/v7**: Raspberry Pi 3/4, modern ARM devices
- **linux/arm/v6**: Raspberry Pi Zero/1, older ARM devices
- **linux/386**: 32-bit Intel/AMD processors
- **linux/ppc64le**: IBM POWER processors
- **linux/s390x**: IBM Z mainframes

Docker will automatically select the correct image for your platform.

----------------------------------------
## What's New in 1.1.16

### Highlights

- **GPS Receiver Compatibility Fix**: Improved handling of GPS receivers that don't report `svid` or `gnssid` fields in satellite data
- **Documentation Improvements**: Docker documentation moved to a separate file, simplified compose configurations, and corrected PPS documentation
- **Build Optimizations**: Multi-platform Docker builds now share a single gps module build step for faster CI/CD

### Changes since v1.1.15

- Move Docker documentation to separate file and simplify compose configs (#31)
- Fix compatibility with GPS receivers missing svid/gnssid fields (#30)
- Fix documentation accuracy issues and incorrect defaults (#29)
- Correct PPS documentation to clarify offset monitoring vs accuracy
- Optimize multi-platform builds by building gps module once in CI/CD (#28)
- Optimize Dockerfile with multi-stage build to speed up multi-platform builds
- Remove deprecated GPSD modules and files to streamline the codebase (#27)
- Update to gpsd version 3.26.1

### Docker Image

The Docker image is available at:
```bash
ghcr.io/brendanbank/gpsd-prometheus-exporter:1.1.16
```

### Usage

```bash
docker run -d \
  --name gpsd-exporter \
  --network host \
  -e GPSD_HOST=localhost \
  ghcr.io/brendanbank/gpsd-prometheus-exporter:1.1.16
```

### Multi-Platform Support

This release includes Docker images for 7 architectures:
- **linux/amd64**: Intel/AMD 64-bit processors
- **linux/arm64**: Apple Silicon, modern ARM64 servers
- **linux/arm/v7**: Raspberry Pi 3/4, modern ARM devices
- **linux/arm/v6**: Raspberry Pi Zero/1, older ARM devices
- **linux/386**: 32-bit Intel/AMD processors
- **linux/ppc64le**: IBM POWER processors
- **linux/s390x**: IBM Z mainframes

Docker will automatically select the correct image for your platform.

----------------------------------------
## What's New in 1.0.2

### Changes since commit a395c6ffe5d6383d6c6d58e4b77c8c803f366180

- e18b986 Refactor GitHub Actions workflow for Docker publishing: remove Trivy security scan job and add support for multiple platforms in the build process.
- 9b2cb45 fix CI/CD workflows
- 0b4f5f4 Update docker-compose.yml to add new environment variables for PPS_TIME1, DEBUG, and VERBOSE, enhancing configuration options for the service.
- 676ec42 Enhance GitHub Actions workflow for Docker publishing by adding Docker Buildx setup and building an image for Trivy vulnerability scanning. Update Trivy scan configuration to use the newly built image and skip version checks.
- ee639ec Update GitHub Actions workflow for Docker publishing: add exit code and severity filters for Trivy scan, and upgrade upload action to v3.
- 7e9d2bf Update README.md to add a closing note wishing users good luck. Test CI/CD
- 70f9be3 auto release notes
- 20b1dc3 dd github actions.
- f827bce Update PUBLISHING.md to remove unnecessary package permissions, add section on enabling package publishing, and include troubleshooting tips for repository settings.
- d2d02b9 Refactor gpsd_exporter.py to use the packaging module for gps version checks, enhancing compatibility and error handling. Add a new PUBLISHING.md file detailing the process for publishing the Docker image to GitHub Container Registry, including CI/CD pipeline features and best practices.
- 1c833b9 Update gpsd_exporter.py to increase default retry delay from 5 to 10 seconds, improve error handling for connection issues, and adjust README.md to clarify gps version requirements, now specifying a minimum of 3.18.
- 915512c raise kb error
- 0e1cdf1 Update Dockerfile to use Python 3.12 for improved compatibility and performance.
- 79e067c Update Dockerfile to install the latest gps package version. Modify gpsd_exporter.py to handle JSON encoding issues in newer Python versions and adjust version constraints for the gps package. Update README.md to reflect the new gps version requirement.
- 3b6d067 Refactor error handling in gpsd_exporter.py to re-raise KeyboardInterrupt for proper shutdown management in the main loop.
- 43a1ba9 Update docker-compose.yml to use specific GitHub username for image. Modify Dockerfile to install gps version 3.25 for compatibility. Enhance gpsd_exporter.py to enforce gps version constraints. Update README.md to reflect the requirement for gps version 3.25.
- 01a69c6 Enhance docker-compose and entrypoint scripts to support new environment variables for verbose output and PPS histogram. Updated README.md to reflect changes in environment variable configuration and added details on enhanced features for local builds.
- f878f1e Update docker-compose.build.yml to set default value for DEBUG variable
- e00de2f Update entrypoint.sh to refine DEBUG variable handling for exporter arguments
- 1937923 docker build with local connections to gpds
- cf22890 Enhance gpsd_exporter.py with connection timeout and retry logic. Updated docker-compose.build.yml to include DEBUG environment variable and set network mode to host.
- d585e85 create a seperate docker-compose file to biuld the image locally.
- 791514a Refactor docker-compose.yml to use environment variables for configuration. Updated README.md to include instructions for creating a .env file and using environment variables with docker-compose.
- 710d79c Enhanced error handling in gpsd_exporter.py to manage missing satellite data and connection issues. Added try-except blocks in key functions to log warnings and errors without crashing the application.

### Docker Image

The Docker image is available at:
```bash
ghcr.io/brendanbank/gpsd-prometheus-exporter:1.0.2
```

### Usage

```bash
docker run -d \
  --name gpsd-exporter \
  -p 9015:9015 \
  -e GPSD_HOST=host.docker.internal \
  ghcr.io/brendanbank/gpsd-prometheus-exporter:1.0.2
```

### Multi-Platform Support

This release includes Docker images for:
- **linux/amd64**: Intel/AMD 64-bit processors
- **linux/arm64/v8**: Apple Silicon, modern ARM64 servers
- **linux/arm/v7**: Raspberry Pi, older ARM devices

Docker will automatically select the correct image for your platform.