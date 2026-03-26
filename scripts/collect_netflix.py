"""
Netflix Fast.com (fast-cli) data collector.
Returns a normalized result dict.

fast --upload --json outputs a single JSON object with fields:
  downloadSpeed, uploadSpeed, downloadUnit, uploadUnit,
  downloaded, uploaded, latency, bufferBloat,
  userLocation, serverLocations, userIp
"""

import subprocess
import json
import datetime

# fast-cli must run with the arm64 Node binary to avoid Puppeteer/Chrome arch issues.
# The x64 Node at /usr/local/bin/node causes Rosetta errors on Apple Silicon.
NODE_ARM64_BIN = "/Users/tansrosen/node-arm64/bin/node"
FAST_SCRIPT = "/Users/tansrosen/node-arm64-global/bin/fast"


def collect():
    """Run fast-cli and return a normalized result dict."""
    last_error = None
    for attempt in range(2):
        result = subprocess.run(
            [NODE_ARM64_BIN, FAST_SCRIPT, "--upload", "--json"],
            capture_output=True,
            text=True,
            timeout=180,
        )
        if result.returncode == 0:
            break
        last_error = f"fast-cli exited {result.returncode}: {result.stderr.strip()}"
    else:
        raise RuntimeError(last_error)

    raw = json.loads(result.stdout.strip())

    download_mbps = float(raw.get("downloadSpeed", 0))
    upload_mbps = float(raw.get("uploadSpeed", 0))
    latency_ms = float(raw.get("latency", 0)) if raw.get("latency") is not None else None
    buffer_bloat_ms = float(raw.get("bufferBloat", 0)) if raw.get("bufferBloat") is not None else None

    server_locations = raw.get("serverLocations", [])
    server_name = ", ".join(server_locations) if server_locations else ""

    timestamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    return {
        "platform": "netflix_fast",
        "tool": "fast-cli",
        "tool_version": "5.2.0",
        "timestamp": timestamp,
        "download_mbps": download_mbps,
        "upload_mbps": upload_mbps,
        "latency_ms": latency_ms,
        "buffer_bloat_ms": buffer_bloat_ms,
        "server_name": server_name,
        "isp": "",
        "server": {
            "locations": server_locations,
        },
        "raw": raw,
    }
