"""
Ookla (speedtest-cli) data collector.
Returns a normalized result dict and the raw parsed JSON.
"""

import subprocess
import json
import datetime

SPEEDTEST_BIN = "/Users/tansrosen/X/newenv/bin/speedtest-cli"


def collect():
    """Run speedtest-cli and return (normalized_dict, raw_dict)."""
    result = subprocess.run(
        [SPEEDTEST_BIN, "--json"],
        capture_output=True,
        text=True,
        timeout=120,
    )

    if result.returncode != 0:
        raise RuntimeError(
            f"speedtest-cli exited {result.returncode}: {result.stderr.strip()}"
        )

    raw = json.loads(result.stdout)

    download_mbps = round(raw["download"] / 1e6, 2)
    upload_mbps = round(raw["upload"] / 1e6, 2)
    latency_ms = round(raw["ping"], 3)

    server = raw.get("server", {})
    server_name = f"{server.get('name', '')} {server.get('sponsor', '')}".strip()
    isp = raw.get("client", {}).get("isp", "")
    timestamp = raw.get("timestamp", datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"))

    normalized = {
        "platform": "ookla",
        "tool": "speedtest-cli",
        "tool_version": "2.1.3",
        "timestamp": timestamp,
        "download_mbps": download_mbps,
        "upload_mbps": upload_mbps,
        "latency_ms": latency_ms,
        "buffer_bloat_ms": None,
        "server_name": server_name,
        "isp": isp,
        "server": {
            "name": server.get("name", ""),
            "sponsor": server.get("sponsor", ""),
            "host": server.get("host", ""),
            "id": server.get("id", ""),
        },
        "client_isp": isp,
        "raw": raw,
    }

    return normalized
