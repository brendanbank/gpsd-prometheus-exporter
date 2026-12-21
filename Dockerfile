# Optimized Dockerfile for multi-platform builds
# The gps Python module is built once in CI/CD and provided as a build context
# This avoids rebuilding the module for each platform (7+ platforms)

# Pinned by digest for reproducible builds; Dependabot (docker ecosystem) bumps it.
FROM python:3.15-alpine@sha256:13776e2caf0d34b5e76aedb7cec8682d4912b694e2cfda15ec7391124c1d211b

ENV PYTHONPATH=/app

LABEL org.opencontainers.image.source="https://github.com/brendanbank/gpsd-prometheus-exporter"
LABEL org.opencontainers.image.description="Prometheus exporter for the gpsd GPS daemon. Collects metrics from the gpsd server and exposes them for scraping."
LABEL org.opencontainers.image.licenses="BSD-3-Clause"

WORKDIR /app

# Pull in Alpine security fixes released after the base image was built,
# install pinned Python deps, then remove pip: it is not needed at runtime
# and its vendored libraries (urllib3, msgpack, setuptools) carry CVEs.
# CI passes the build date as APK_UPGRADE_DATE: a changed value invalidates
# the layer cache from here on, so a cached layer never pins stale packages.
ARG APK_UPGRADE_DATE=unset
COPY requirements.txt /tmp/requirements.txt
RUN echo "OS packages upgraded on ${APK_UPGRADE_DATE}" \
    && apk upgrade --no-cache \
    && pip install --no-cache-dir -r /tmp/requirements.txt \
    && pip uninstall -y pip \
    && rm -f /tmp/requirements.txt

# Copy pre-built gps module from build context (provided by CI/CD or local build)
# For CI/CD: The gps module is built once and downloaded as an artifact
# For local: Run 'make all' to build the gps module before building the Docker image
COPY gps /app/gps

# Copy only required runtime files
COPY --chmod=755 entrypoint.sh /app/
COPY gpsd_exporter.py /app/

ENV GEOPOINT_LON=-77.03655125936501
ENV GEOPOINT_LAT=38.897809878104574

EXPOSE 9015

# Run unprivileged: the exporter port (9015) does not need root.
USER nobody:nogroup

CMD [ "./entrypoint.sh" ]
