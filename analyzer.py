#!/usr/bin/env python3
"""Summarize a web server access log (Common/Combined Log Format)."""
import argparse
import json
import re
import sys
from collections import Counter

LINE = re.compile(
    r'^(?P<ip>\S+) \S+ \S+ \[(?P<time>[^\]]+)\] "(?P<method>[A-Z]+) (?P<path>\S+)[^"]*" (?P<status>\d{3}) (?P<size>\d+|-)'
)


def parse_line(line: str):
    m = LINE.match(line)
    if not m:
        return None
    d = m.groupdict()
    d["status"] = int(d["status"])
    d["path"] = d["path"].split("?")[0]
    return d


def analyze(lines, top: int = 5) -> dict:
    ips, paths, statuses, errors = Counter(), Counter(), Counter(), Counter()
    total = bad = 0
    for line in lines:
        if not line.strip():
            continue
        entry = parse_line(line)
        if entry is None:
            bad += 1
            continue
        total += 1
        ips[entry["ip"]] += 1
        paths[entry["path"]] += 1
        statuses[entry["status"] // 100] += 1
        if entry["status"] >= 400:
            errors[entry["path"]] += 1
    return {
        "total_requests": total,
        "unparsed_lines": bad,
        "status_classes": {f"{k}xx": v for k, v in sorted(statuses.items())},
        "error_rate_pct": round(100 * (statuses.get(4, 0) + statuses.get(5, 0)) / total, 2) if total else 0.0,
        "top_ips": ips.most_common(top),
        "top_paths": paths.most_common(top),
        "top_error_paths": errors.most_common(top),
    }


def format_report(r: dict) -> str:
    out = [
        f"Requests: {r['total_requests']}  (unparsed: {r['unparsed_lines']})",
        f"Status classes: {r['status_classes']}",
        f"Error rate: {r['error_rate_pct']}%",
    ]
    for title, key in [("Top IPs", "top_ips"), ("Top paths", "top_paths"), ("Top error paths", "top_error_paths")]:
        out.append(f"\n{title}:")
        out += [f"  {count:>6}  {name}" for name, count in r[key]] or ["  (none)"]
    return "\n".join(out)


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("logfile", nargs="?", help="Log file (default: stdin)")
    p.add_argument("--top", type=int, default=5)
    p.add_argument("--json", action="store_true", help="Output JSON")
    args = p.parse_args()
    stream = open(args.logfile, encoding="utf-8", errors="replace") if args.logfile else sys.stdin
    with stream:
        result = analyze(stream, args.top)
    print(json.dumps(result, indent=2) if args.json else format_report(result))


if __name__ == "__main__":
    main()
