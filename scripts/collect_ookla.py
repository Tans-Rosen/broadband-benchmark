"""
Ookla (official speedtest CLI) data collector.
Returns a normalized result dict and the raw parsed JSON.

Uses the official Ookla CLI binary (not the unofficial speedtest-cli PyPI package).
JSON output fields:
  download.bandwidth  (bytes/s) -> Mbps
  upload.bandwidth    (bytes/s) -> Mbps
  ping.latency        (ms)
  server.name + server.location -> server_name
  isp
"""

import subprocess
import json
import datetime

SPEEDTEST_BIN = "/Users/tansrosen/bin/speedtest"


def collect():
    """Run the official Ookla speedtest CLI and return a normalized result dict."""
    result = subprocess.run(
        [SPEEDTEST_BIN, "--format=json", "--accept-license", "--accept-gdpr"],
        capture_output=True,
        text=True,
        timeout=120,
    )

    if result.returncode != 0:
        raise RuntimeError(
            f"speedtest exited {result.returncode}: {result.stderr.strip()}"
        )

    raw = json.loads(result.stdout)

    download_mbps = round(raw["download"]["bandwidth"] * 8 / 1e6, 2)
    upload_mbps = round(raw["upload"]["bandwidth"] * 8 / 1e6, 2)
    latency_ms = round(raw["ping"]["latency"], 3)

    server = raw.get("server", {})
    server_name = f"{server.get('name', '')} {server.get('location', '')}".strip()
    isp = raw.get("isp", "")
    timestamp = raw.get("timestamp", datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"))

    normalized = {
        "platform": "ookla",
        "tool": "speedtest",
        "tool_version": "1.2.0",
        "timestamp": timestamp,
        "download_mbps": download_mbps,
        "upload_mbps": upload_mbps,
        "latency_ms": latency_ms,
        "buffer_bloat_ms": None,
        "server_name": server_name,
        "isp": isp,
        "server": {
            "name": server.get("name", ""),
            "location": server.get("location", ""),
            "host": server.get("host", ""),
            "id": server.get("id", ""),
        },
        "client_isp": isp,
        "raw": raw,
    }

    return normalized
