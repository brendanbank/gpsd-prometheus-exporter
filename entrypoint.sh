#!/bin/sh
# Map environment variables to gpsd_exporter.py CLI flags.
# Arguments are accumulated with "set --" so values are passed as single,
# quoted arguments (no word splitting or globbing of env var contents).

set -- --offset-from-geopoint

if [ "${DEBUG}" != "0" ] && [ -n "${DEBUG}" ]; then
  set -- "$@" -d
fi

# Add verbose flag if VERBOSE is set
if [ -n "${VERBOSE}" ]; then
  set -- "$@" -v
fi

if [ -n "${GPSD_HOST}" ]; then
  set -- "$@" --hostname "${GPSD_HOST}"
fi
if [ -n "${GPSD_PORT}" ]; then
  set -- "$@" --port "${GPSD_PORT}"
fi
if [ -n "${EXPORTER_PORT}" ]; then
  set -- "$@" --exporter-port "${EXPORTER_PORT}"
fi
if [ -n "${LISTEN_ADDRESS}" ]; then
  set -- "$@" --listen-address "${LISTEN_ADDRESS}"
fi

if [ -n "${GEOPOINT_LON}" ]; then
  set -- "$@" --geopoint-lon "${GEOPOINT_LON}"
fi
if [ -n "${GEOPOINT_LAT}" ]; then
  set -- "$@" --geopoint-lat "${GEOPOINT_LAT}"
fi

if [ -n "${GEO_BUCKET_SIZE}" ]; then
  set -- "$@" --geo-bucket-size "${GEO_BUCKET_SIZE}"
fi
if [ -n "${GEO_BUCKET_COUNT}" ]; then
  set -- "$@" --geo-bucket-count "${GEO_BUCKET_COUNT}"
fi

if [ -n "${PPS_BUCKET_SIZE}" ]; then
  set -- "$@" --pps-bucket-size "${PPS_BUCKET_SIZE}"
fi
if [ -n "${PPS_BUCKET_COUNT}" ]; then
  set -- "$@" --pps-bucket-count "${PPS_BUCKET_COUNT}"
fi

# Add PPS histogram support if PPS_TIME1 is set
if [ -n "${PPS_TIME1}" ]; then
  set -- "$@" --pps-histogram --pps-time1 "${PPS_TIME1}"
fi

echo ./gpsd_exporter.py "$@"
# exec so the exporter is PID 1 and receives SIGTERM from docker stop
exec ./gpsd_exporter.py "$@"
