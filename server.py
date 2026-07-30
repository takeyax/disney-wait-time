#!/usr/bin/env python3
import json
import os
import time
import urllib.request
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent
INDEX = ROOT / "index.html"
CACHE = {"at": 0, "data": None}
CACHE_SECONDS = 120
PARKS = {"land": 274, "sea": 275}


def fetch_park(park_id):
    url = f"https://queue-times.com/parks/{park_id}/queue_times.json"
    req = urllib.request.Request(url, headers={
        "User-Agent": "DisneyWaitBoard/1.1 (+public wait time viewer)",
        "Accept": "application/json",
    })
    with urllib.request.urlopen(req, timeout=15) as res:
        raw = json.load(res)
    rides = []
    for land in raw.get("lands", []):
        for ride in land.get("rides", []):
            rides.append({
                "id": ride.get("id"),
                "name": ride.get("name", ""),
                "area": land.get("name", ""),
                "is_open": bool(ride.get("is_open")),
                "wait_time": ride.get("wait_time", 0),
                "last_updated": ride.get("last_updated"),
            })
    for ride in raw.get("rides", []):
        rides.append({
            "id": ride.get("id"),
            "name": ride.get("name", ""),
            "area": "",
            "is_open": bool(ride.get("is_open")),
            "wait_time": ride.get("wait_time", 0),
            "last_updated": ride.get("last_updated"),
        })
    return rides


def get_waits():
    now = time.time()
    if CACHE["data"] is not None and now - CACHE["at"] < CACHE_SECONDS:
        return CACHE["data"]
    data = {k: fetch_park(pid) for k, pid in PARKS.items()}
    data["fetched_at"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    CACHE.update(at=now, data=data)
    return data


class Handler(BaseHTTPRequestHandler):
    def send_common_headers(self, content_type, length=None, cache_control="no-store"):
        self.send_header("Content-Type", content_type)
        self.send_header("Cache-Control", cache_control)
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Permissions-Policy", "geolocation=(), microphone=(), camera=()")
        if length is not None:
            self.send_header("Content-Length", str(length))

    def do_GET(self):
        path = urlparse(self.path).path

        if path in ("/", "/index.html"):
            try:
                payload = INDEX.read_bytes()
                self.send_response(200)
                self.send_common_headers("text/html; charset=utf-8", len(payload), "public, max-age=300")
                self.end_headers()
                self.wfile.write(payload)
            except OSError:
                self.send_error(500)
            return

        if path == "/api/waits":
            try:
                payload = json.dumps(get_waits(), ensure_ascii=False).encode("utf-8")
                self.send_response(200)
            except Exception as e:
                payload = json.dumps({"error": "wait-time upstream unavailable", "detail": str(e)}, ensure_ascii=False).encode("utf-8")
                self.send_response(502)
            self.send_common_headers("application/json; charset=utf-8", len(payload))
            self.end_headers()
            self.wfile.write(payload)
            return

        if path == "/healthz":
            payload = b"ok"
            self.send_response(200)
            self.send_common_headers("text/plain; charset=utf-8", len(payload), "no-store")
            self.end_headers()
            self.wfile.write(payload)
            return

        self.send_error(404)

    def log_message(self, fmt, *args):
        print("[%s] %s" % (self.log_date_time_string(), fmt % args))


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8000"))
    print(f"Disney Wait Board listening on 0.0.0.0:{port}")
    ThreadingHTTPServer(("0.0.0.0", port), Handler).serve_forever()
