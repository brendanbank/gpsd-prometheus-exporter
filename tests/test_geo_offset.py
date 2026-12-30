#!/usr/bin/env python3
"""Unit tests for the geographic offset (x/y) histograms.

The ``gps`` and ``prometheus_client`` modules are stubbed before importing
the exporter so these tests run anywhere (no gpsd build, no pip installs):
they check the exporter's own sign/wiring logic, not those libraries.

Run with:  python3 -m unittest tests.test_geo_offset -v
       or:  python3 tests/test_geo_offset.py
"""

import math
import os
import sys
import types
import unittest
from types import SimpleNamespace

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))


def _earth_distance_small(c1, c2):
    """Haversine distance in meters, standing in for gps.misc."""
    lat1, lon1 = map(math.radians, c1)
    lat2, lon2 = map(math.radians, c2)
    h = (math.sin((lat2 - lat1) / 2) ** 2
         + math.cos(lat1) * math.cos(lat2) * math.sin((lon2 - lon1) / 2) ** 2)
    return 2 * 6371000 * math.asin(math.sqrt(h))


def _install_stubs():
    gps = types.ModuleType("gps")
    gps.__version__ = "3.28"
    gps.misc = SimpleNamespace(EarthDistanceSmall=_earth_distance_small)
    sys.modules["gps"] = gps

    prom = types.ModuleType("prometheus_client")

    class _Metric:
        def __init__(self, name, documentation, labelnames=(), **kwargs):
            self.name = name
            self.documentation = documentation
            self.observed = []
            self.value = None

        def labels(self, *args):
            return self

        def set(self, value):
            self.value = value

        def inc(self):
            self.value = (self.value or 0) + 1

        def info(self, values):
            self.value = values

        def observe(self, value):
            self.observed.append(value)

    class _Registry:
        def register(self, collector):
            pass

    prom.Histogram = _Metric
    prom.Gauge = _Metric
    prom.Info = _Metric
    prom.CollectorRegistry = _Registry
    prom.start_http_server = lambda *a, **k: None
    core = types.ModuleType("prometheus_client.metrics_core")
    core.GaugeMetricFamily = _Metric
    prom.metrics_core = core
    sys.modules["prometheus_client"] = prom
    sys.modules["prometheus_client.metrics_core"] = core


_install_stubs()
import gpsd_exporter  # noqa: E402


class Msg(dict):
    """gpsd message: dict access plus attribute access, like gps.gpsdata."""

    def __getattr__(self, name):
        try:
            return self[name]
        except KeyError:
            raise AttributeError(name)


class FakeGpsd:
    def __init__(self, msg):
        self._msg = msg

    def next(self):
        return self._msg


def make_args(**overrides):
    args = SimpleNamespace(
        debug=0, pps=False, geo_offset=True, geo_lat=52.0, geo_lon=5.0,
        geo_bucket_size=0.5, geo_bucket_count=40, mon_satellites=True,
    )
    for key, value in overrides.items():
        setattr(args, key, value)
    return args


class MeterOffsetSmallTest(unittest.TestCase):
    def test_north_east_of_reference_is_positive(self):
        dx, dy = gpsd_exporter.MeterOffsetSmall((52.0, 5.0), (52.001, 5.001))
        self.assertGreater(dx, 0)   # east of the reference point
        self.assertGreater(dy, 0)   # north of the reference point
        self.assertAlmostEqual(dy, 111.2, delta=1.0)
        self.assertAlmostEqual(dx, 68.5, delta=1.0)

    def test_south_west_of_reference_is_negative(self):
        dx, dy = gpsd_exporter.MeterOffsetSmall((52.0, 5.0), (51.999, 4.999))
        self.assertLess(dx, 0)
        self.assertLess(dy, 0)


class GeoHistogramWiringTest(unittest.TestCase):
    def test_x_histogram_gets_east_offset_y_gets_north_offset(self):
        args = make_args()
        metrics = gpsd_exporter.init_metrics(args)
        by_name = {m.name: m for m in metrics.values() if hasattr(m, "name")}

        # Position ~111 m north and ~68 m east of the reference point.
        tpv = Msg({"class": "TPV", "mode": 3, "lat": 52.001, "lon": 5.001})
        gpsd_exporter.getPositionData(FakeGpsd(tpv), metrics, args)

        x_hist = by_name["gpsd_geo_bearing_x_histogram"]
        y_hist = by_name["gpsd_geo_bearing_y_histogram"]
        self.assertEqual(len(x_hist.observed), 1)
        self.assertEqual(len(y_hist.observed), 1)
        self.assertAlmostEqual(x_hist.observed[0], 68.5, delta=1.0)
        self.assertAlmostEqual(y_hist.observed[0], 111.2, delta=1.0)
        self.assertIn("X offset", x_hist.documentation)
        self.assertIn("Y offset", y_hist.documentation)


if __name__ == "__main__":
    unittest.main()
