from __future__ import annotations

import argparse
from datetime import date
from pathlib import Path

from pipelines.engine import run_pipeline


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run the Novel Nuance discovery pipeline.")
    parser.add_argument("--workspace", default=".", help="Workspace root containing data/, generated/, and site/.")
    parser.add_argument("--date", default=date.today().isoformat(), help="Snapshot date in YYYY-MM-DD format.")
    parser.add_argument("--fixtures", help="Optional JSON fixture file for repeatable runs.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    workspace = Path(args.workspace).resolve()
    snapshot_date = date.fromisoformat(args.date)
    fixtures_path = Path(args.fixtures).resolve() if args.fixtures else None
    overview = run_pipeline(workspace=workspace, snapshot_date=snapshot_date, fixtures_path=fixtures_path)
    print(f"Generated snapshot {overview['snapshot_date']} with {len(overview['overview']['proven_rising'])} tracked items.")


if __name__ == "__main__":
    main()

