"""
M-Lab (ndt7-client) data collector.
Returns a normalized result dict.

ndt7-client with -format json emits one JSON object per line on stdout.
Each line has the shape:
  {"Key": "starting"|"connected"|"measurement", "Value": {...}}

For "connected":   Value.Server -> server hostname
For "measurement": Value.Origin ("client"|"server"), Value.Test ("download"|"upload")
  - client-origin: Value.AppInfo.{NumBytes, ElapsedTime} -> speed
  - server-origin: Value.TCPInfo.MinRTT, Value.BBRInfo.MinRTT -> latency (microseconds)

Speed formula: (NumBytes * 8) / ElapsedTime  [ElapsedTime in microseconds -> result in Mbps]
RTT formula:   MinRTT / 1000                 [microseconds -> milliseconds]
"""

import subprocess
import json
import datetime
import re

NDT7_BIN = "/Users/tansrosen/go-workspace/bin/ndt7-client"


def _parse_json_lines(output):
    """Parse ndt7-client -format json line-by-line output."""
    download_mbps = None
    upload_mbps = None
    min_rtt_us = None   # track smallest MinRTT seen (microseconds)
    server_name = None

    for line in output.splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            obj = json.loads(line)
        except json.JSONDecodeError:
            continue

        key = obj.get("Key", "")
        value = obj.get("Value", {})

        # Server hostname from "connected" event
        if key == "connected" and value.get("Server"):
            server_name = value["Server"]

        if key != "measurement":
            continue

        origin = value.get("Origin", "")
        test = value.get("Test", "")   # "download" or "upload"

        # Speed from AppInfo (client-origin; keep updating to capture the final value)
        app = value.get("AppInfo", {})
        if origin == "client" and app.get("NumBytes") and app.get("ElapsedTime"):
            speed = round((app["NumBytes"] * 8) / app["ElapsedTime"], 2)
            if test == "download":
                download_mbps = speed
            elif test == "upload":
                upload_mbps = speed

        # Latency from server-origin measurements during download test
        if origin == "server" and test == "download":
            tcp = value.get("TCPInfo", {})
            bbr = value.get("BBRInfo", {})
            # Prefer TCPInfo.MinRTT (min observed RTT), fallback to BBRInfo.MinRTT
            candidate = tcp.get("MinRTT") or bbr.get("MinRTT")
            if candidate and candidate > 0:
                if min_rtt_us is None or candidate < min_rtt_us:
                    min_rtt_us = candidate

    latency_ms = round(min_rtt_us / 1000, 2) if min_rtt_us else None
    return download_mbps, upload_mbps, latency_ms, server_name


def _parse_human_output(output):
    """
    Fallback: parse human-readable output from ndt7-client.
    Looks for lines like:
      [...] [download] 509.84 Mbit/s
    """
    download_mbps = None
    upload_mbps = None

    for line in output.splitlines():
        m = re.search(r'\[download\]\s+([\d.]+)\s+Mbit/s', line, re.IGNORECASE)
        if m:
            download_mbps = float(m.group(1))
        m = re.search(r'\[upload\]\s+([\d.]+)\s+Mbit/s', line, re.IGNORECASE)
        if m:
            upload_mbps = float(m.group(1))
        m = re.search(r'download=([\d.]+)\s+Mbit/s', line, re.IGNORECASE)
        if m:
            download_mbps = float(m.group(1))
        m = re.search(r'upload=([\d.]+)\s+Mbit/s', line, re.IGNORECASE)
        if m:
            upload_mbps = float(m.group(1))

    return download_mbps, upload_mbps


def collect():
    """Run ndt7-client and return a normalized result dict."""
    download_mbps = upload_mbps = latency_ms = server_name = None
    last_stdout = last_stderr = ""

    for attempt in range(2):
        result = subprocess.run(
            [NDT7_BIN, "-format", "json"],
            capture_output=True,
            text=True,
            timeout=180,
        )
        last_stdout, last_stderr = result.stdout, result.stderr

        # ndt7-client writes all output to stdout with -format json
        combined = result.stdout + "\n" + result.stderr
        download_mbps, upload_mbps, latency_ms, server_name = _parse_json_lines(combined)

        # Fallback to human-readable parsing if JSON parse yielded nothing
        if download_mbps is None or upload_mbps is None:
            dl, ul = _parse_human_output(combined)
            if download_mbps is None:
                download_mbps = dl
            if upload_mbps is None:
                upload_mbps = ul

        if download_mbps is not None:
            break

    if download_mbps is None:
        raise RuntimeError(
            f"Failed to parse download speed from ndt7-client output.\n"
            f"stdout: {last_stdout[:500]}\nstderr: {last_stderr[:500]}"
        )

    timestamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    return {
        "platform": "mlab",
        "tool": "ndt7-client",
        "tool_version": "v0.10.1",
        "timestamp": timestamp,
        "download_mbps": download_mbps,
        "upload_mbps": upload_mbps,
        "latency_ms": latency_ms,
        "buffer_bloat_ms": None,
        "server_name": server_name or "",
        "isp": "",
        "server": {
            "name": server_name or "",
        },
    }
