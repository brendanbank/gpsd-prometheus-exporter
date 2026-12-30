#!/usr/bin/env python3
"""Check that a running exporter, fed by tests/fake_gpsd.py, exposes the
expected metrics. Polls the endpoint until every check passes or the
timeout runs out, then prints what is still missing and exits 1.

Expects the exporter to run with --pps-histogram and --offset-from-geopoint
--geopoint-lat 52 --geopoint-lon 5.

Usage: check_metrics.py [--url http://127.0.0.1:9015/metrics] [--timeout 60]
"""

import argparse
import re
import sys
import time
import urllib.request

# Values the fake gpsd sends; see fake_gpsd.py.
EXACT = {
    'gpsd_lat': 52.0001,
    'gpsd_long': 5.0001,
    'gpsd_mode': 3,
    'gpsd_altHAE': 50.5,
    'gpsd_leapseconds': 18,
    'gpsd_hdop': 0.75,
    'gpsd_pdop': 1.25,
    'gpsd_sat_seen': 3,
    'gpsd_sat_used': 2,
    'gpsd_sat_ss{PRN="5",gnssid="0",svid="5",used="True"}': 42.0,
    # Missing svid/gnssid fall back to PRN and 0.
    'gpsd_sat_ss{PRN="77",gnssid="0",svid="77",used="False"}': 20.0,
}

# Mean of a histogram (sum / count), in meters. The fake position is north-east
# of the reference point (52, 5), so x (east) and y (north) are both positive;
# their different sizes also catch the two histograms being swapped.
MEAN = {
    'gpsd_geo_bearing_x_histogram': 6.85,
    'gpsd_geo_bearing_y_histogram': 11.13,
}
MEAN_TOLERANCE = 0.05

# Series that must exist with a value above zero.
POSITIVE = [
    'gpsd_version_info{proto_major="3",proto_minor="15",release="3.28-fake",rev="3.28-fake"}',
    'gpsd_pps_histogram_count{device="/dev/pps0"}',
    'gpsd_geo_offset_m_histogram_count',
]

# Label sets that must appear somewhere in a series name.
PRESENT = [
    'gpsd_devices_info{',
    'device="/dev/ttyFAKE0"',
    'driver="u-blox"',
]


def parse(text):
    series = {}
    for line in text.splitlines():
        if not line or line.startswith('#'):
            continue
        m = re.match(r'^(\S+(?:\{.*\})?)\s+(\S+)$', line)
        if m:
            series[m.group(1)] = float(m.group(2))
    return series


def failures(text):
    series = parse(text)
    out = []
    for name, want in EXACT.items():
        got = series.get(name)
        if got is None or abs(got - want) > 1e-6:
            out.append(f'{name}: want {want}, got {got}')
    for name, want in MEAN.items():
        count = series.get(name + '_count', 0)
        got = series.get(name + '_sum', 0) / count if count else None
        if got is None or abs(got - want) > MEAN_TOLERANCE:
            out.append(f'{name} mean: want {want}, got {got}')
    for name in POSITIVE:
        if series.get(name, 0) <= 0:
            out.append(f'{name}: want > 0, got {series.get(name)}')
    if not any(all(p in name for p in PRESENT) for name in series):
        out.append('gpsd_devices_info for /dev/ttyFAKE0 not found')
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--url', default='http://127.0.0.1:9015/metrics')
    parser.add_argument('--timeout', type=float, default=60)
    args = parser.parse_args()

    deadline = time.monotonic() + args.timeout
    problems = ['exporter did not answer']
    text = ''
    while time.monotonic() < deadline:
        try:
            with urllib.request.urlopen(args.url, timeout=5) as resp:
                text = resp.read().decode()
            problems = failures(text)
            if not problems:
                total = len(EXACT) + len(MEAN) + len(POSITIVE) + 1
                print(f'OK: all {total} checks passed')
                return 0
        except OSError as e:
            problems = [f'exporter did not answer: {e}']
        time.sleep(1)

    print('FAILED:', *problems, sep='\n  ', file=sys.stderr)
    if text:
        print('\nLast scrape:\n' + text, file=sys.stderr)
    return 1


if __name__ == '__main__':
    sys.exit(main())
