#!/usr/bin/env python3
from __future__ import annotations

import json
import sys
from pathlib import Path


def main() -> int:
    if len(sys.argv) != 2:
        print("usage: docusaurus_benchmark.py <generated-api-overview-json>", file=sys.stderr)
        return 2

    overview_path = Path(sys.argv[1]).resolve()
    payload = json.loads(overview_path.read_text(encoding="utf-8"))
    programming = payload.get("domains", {}).get("programming", {})
    rising = programming.get("proven_rising", [])
    matches = [item for item in rising if item.get("title") == "Docusaurus"]
    if not matches:
        print("FAIL: Docusaurus missing from programming proven_rising rankings.")
        return 1

    item = matches[0]
    print("PASS: Docusaurus benchmark satisfied.")
    print(f"title={item['title']}")
    print(f"slug={item['slug']}")
    print(f"score={item['scores']['proven_rising']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
