# Log Analyzer

A Python CLI that turns a raw web server access log into a readable report: request counts, status-class breakdown, error rate, busiest IPs/paths and the paths that fail most.

## Usage
```bash
python analyzer.py sample.log
python analyzer.py access.log --top 10 --json
cat access.log | python analyzer.py        # reads stdin too
python -m unittest discover tests
```

## Highlights
- Streams line by line (constant memory, works on huge logs)
- Tolerates malformed lines and reports how many were skipped
- Human-readable or JSON output, so it can feed other tools
- Zero dependencies
