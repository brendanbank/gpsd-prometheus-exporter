#!/usr/bin/env python3
"""Minimal fake gpsd for integration tests.

Listens on a TCP port and, for every client, sends a VERSION banner, then
a DEVICES message and a steady stream of TPV, SKY and PPS reports, the way
gpsd does after a ?WATCH. Only the standard library is used, so it runs on
the CI runner without the gps module.

Usage: fake_gpsd.py [--host 127.0.0.1] [--port 2947]
"""

import argparse
import json
import socket
import socketserver
import time

VERSION = {"class": "VERSION", "release": "3.28-fake", "rev": "3.28-fake",
           "proto_major": 3, "proto_minor": 15}

DEVICES = {"class": "DEVICES", "devices": [
    {"class": "DEVICE", "path": "/dev/ttyFAKE0", "driver": "u-blox",
     "subtype": "SW FAKE", "activated": "2026-01-01T00:00:00.000Z",
     "flags": 1, "native": 1, "bps": 9600, "parity": "N", "stopbits": 1,
     "cycle": 1.00, "mincycle": 0.25},
]}

TPV = {"class": "TPV", "device": "/dev/ttyFAKE0", "mode": 3, "status": 2,
       "time": "2026-01-01T00:00:00.000Z", "leapseconds": 18,
       "lat": 52.0001, "lon": 5.0001, "altHAE": 50.5, "altMSL": 7.25,
       "ept": 0.005, "epx": 1.5, "epy": 2.5, "epv": 3.5, "eph": 4.5,
       "sep": 5.5, "geoidSep": 43.25, "velN": 0.0, "velE": 0.0, "velD": 0.0}

SKY = {"class": "SKY", "device": "/dev/ttyFAKE0", "hdop": 0.75, "pdop": 1.25,
       "vdop": 1.0, "gdop": 1.5, "tdop": 0.5, "xdop": 0.5, "ydop": 0.5,
       "nSat": 3, "uSat": 2, "satellites": [
           {"PRN": 5, "gnssid": 0, "svid": 5, "el": 45.0, "az": 120.0,
            "ss": 42.0, "used": True, "health": 1},
           {"PRN": 12, "gnssid": 0, "svid": 12, "el": 30.0, "az": 240.0,
            "ss": 35.0, "used": True, "health": 1},
           # No svid/gnssid: older receivers omit them; exporter must cope.
           {"PRN": 77, "el": 10.0, "az": 10.0, "ss": 20.0, "used": False},
       ]}


def pps():
    now = int(time.time())
    return {"class": "PPS", "device": "/dev/pps0", "real_sec": now,
            "real_nsec": 0, "clock_sec": now, "clock_nsec": 500,
            "precision": -20}


class Handler(socketserver.BaseRequestHandler):
    def send(self, msg):
        self.request.sendall((json.dumps(msg) + "\r\n").encode())

    def handle(self):
        try:
            self.send(VERSION)
            self.request.settimeout(5)
            try:
                self.request.recv(4096)  # the client's ?WATCH command
            except socket.timeout:
                pass
            self.send(DEVICES)
            while True:
                self.send(TPV)
                self.send(SKY)
                self.send(pps())
                time.sleep(0.2)
        except (BrokenPipeError, ConnectionResetError):
            pass


class Server(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=2947)
    args = parser.parse_args()
    with Server((args.host, args.port), Handler) as server:
        print(f"fake gpsd listening on {args.host}:{args.port}", flush=True)
        server.serve_forever()


if __name__ == "__main__":
    main()
