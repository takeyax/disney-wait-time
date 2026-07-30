#!/usr/bin/env python3
import json
import os
import time
import urllib.request
import urllib.error
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CACHE = {"at": 0, "data": None}
CACHE_SECONDS = 60
PARKS = {"land": 274, "sea": 275}


def fetch_park(park_id):
    url = f"https://queue-times.com/parks/{park_id}/queue_times.json"
    req = urllib.request.Request(url, headers={
        "User-Agent": "DisneyWaitBoard/1.0 (personal-use wait time viewer)",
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
            "id": ride.get("id"), "name": ride.get("name", ""), "area": "",
            "is_open": bool(ride.get("is_open")), "wait_time": ride.get("wait_time", 0),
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


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def do_GET(self):
        if self.path.split("?", 1)[0] == "/api/waits":
            try:
                payload = json.dumps(get_waits(), ensure_ascii=False).encode("utf-8")
                self.send_response(200)
            except Exception as e:
                payload = json.dumps({"error": str(e)}, ensure_ascii=False).encode("utf-8")
                self.send_response(502)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)
            return
        return super().do_GET()

    def log_message(self, fmt, *args):
        print("[%s] %s" % (self.log_date_time_string(), fmt % args))


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8000"))
    print(f"Disney Wait Board: http://localhost:{port}")
    print("終了するには Ctrl+C を押してください。")
    ThreadingHTTPServer(("127.0.0.1", port), Handler).serve_forever()
