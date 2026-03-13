#!/usr/bin/env python3
"""
Daily broadband benchmark orchestrator.

Runs all three platform collectors in sequence and writes results to:
  - data/all_runs.csv       (master flat CSV, one row per platform run)
  - data/raw/YYYY-MM-DD/    (individual JSON files, one per platform)

Usage:
  python3 run_daily.py                    # location defaults to "home"
  python3 run_daily.py --location campus
  python3 run_daily.py --location coffee
"""

import argparse
import csv
import datetime
import json
import os
import sys
import traceback

# Project root is one directory up from this script
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DATA_DIR = os.path.join(PROJECT_ROOT, "data")
CSV_PATH = os.path.join(DATA_DIR, "all_runs.csv")

CSV_HEADER = [
    "timestamp",
    "date",
    "location",
    "platform",
    "download_mbps",
    "upload_mbps",
    "latency_ms",
    "buffer_bloat_ms",
    "server_name",
    "isp",
    "tool",
    "tool_version",
    "run_success",
    "error_msg",
]

VALID_LOCATIONS = {"home", "campus", "coffee"}


def utcnow():
    return datetime.datetime.now(datetime.timezone.utc)


def get_today_str():
    return utcnow().strftime("%Y-%m-%d")


def get_raw_dir(date_str):
    raw_dir = os.path.join(DATA_DIR, "raw", date_str)
    os.makedirs(raw_dir, exist_ok=True)
    return raw_dir


def ensure_csv_header():
    os.makedirs(DATA_DIR, exist_ok=True)
    if not os.path.exists(CSV_PATH):
        with open(CSV_PATH, "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(CSV_HEADER)


def append_csv_row(row_dict):
    with open(CSV_PATH, "a", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=CSV_HEADER, extrasaction="ignore")
        writer.writerow(row_dict)


def save_raw_json(data, platform, date_str, raw_dir):
    # Use a sanitized timestamp for the filename
    ts = data.get("timestamp", utcnow().strftime("%Y%m%dT%H%M%SZ"))
    ts_safe = ts.replace(":", "").replace("-", "").replace(".", "")
    filename = f"{platform}_{ts_safe}.json"
    path = os.path.join(raw_dir, filename)
    with open(path, "w") as f:
        json.dump(data, f, indent=2)
    return path


def run_collector(module_name, location, date_str, raw_dir):
    """Import and run a collector module. Returns a CSV row dict."""
    import importlib
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

    timestamp = utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")

    try:
        mod = importlib.import_module(module_name)
        data = mod.collect()

        json_path = save_raw_json(data, data["platform"], date_str, raw_dir)
        print(f"  [{data['platform']}] OK — "
              f"down={data['download_mbps']} Mbps  "
              f"up={data['upload_mbps']} Mbps  "
              f"latency={data.get('latency_ms')} ms  "
              f"→ {os.path.relpath(json_path, PROJECT_ROOT)}")

        return {
            "timestamp": data.get("timestamp", timestamp),
            "date": date_str,
            "location": location,
            "platform": data["platform"],
            "download_mbps": data.get("download_mbps", ""),
            "upload_mbps": data.get("upload_mbps", ""),
            "latency_ms": data.get("latency_ms", ""),
            "buffer_bloat_ms": data.get("buffer_bloat_ms") or "",
            "server_name": data.get("server_name", ""),
            "isp": data.get("isp", ""),
            "tool": data.get("tool", ""),
            "tool_version": data.get("tool_version", ""),
            "run_success": "true",
            "error_msg": "",
        }

    except Exception as e:
        err = str(e)
        print(f"  [{module_name}] FAILED — {err}", file=sys.stderr)
        traceback.print_exc(file=sys.stderr)

        # Determine platform name from module name for the failure row
        platform_map = {
            "collect_ookla": "ookla",
            "collect_mlab": "mlab",
            "collect_netflix": "netflix_fast",
        }
        platform = platform_map.get(module_name, module_name)

        return {
            "timestamp": timestamp,
            "date": date_str,
            "location": location,
            "platform": platform,
            "download_mbps": "",
            "upload_mbps": "",
            "latency_ms": "",
            "buffer_bloat_ms": "",
            "server_name": "",
            "isp": "",
            "tool": "",
            "tool_version": "",
            "run_success": "false",
            "error_msg": err[:200],
        }


def main():
    parser = argparse.ArgumentParser(description="Run daily broadband benchmark.")
    parser.add_argument(
        "--location",
        default="home",
        choices=sorted(VALID_LOCATIONS),
        help="Current test location (default: home)",
    )
    args = parser.parse_args()

    location = args.location
    date_str = get_today_str()
    raw_dir = get_raw_dir(date_str)
    ensure_csv_header()

    print(f"=== Broadband Benchmark — {date_str} — location: {location} ===")

    collectors = ["collect_ookla", "collect_mlab", "collect_netflix"]
    results = []

    for collector in collectors:
        row = run_collector(collector, location, date_str, raw_dir)
        append_csv_row(row)
        results.append(row)

    successes = sum(1 for r in results if r["run_success"] == "true")
    print(f"\n{successes}/{len(results)} platforms succeeded.")
    print(f"CSV: {os.path.relpath(CSV_PATH, PROJECT_ROOT)}")

    if successes < len(results):
        sys.exit(1)


if __name__ == "__main__":
    main()
