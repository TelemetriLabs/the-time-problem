#!/usr/bin/env python3
import argparse
import datetime
import json
import os
import time
from pathlib import Path


def now_truth():
    epoch_ns = time.time_ns()
    mono_ns = time.monotonic_ns()
    utc_iso = datetime.datetime.fromtimestamp(
        epoch_ns / 1_000_000_000, tz=datetime.timezone.utc
    ).isoformat(timespec="microseconds")
    return utc_iso, epoch_ns, mono_ns


def append_event(out_file: Path, record: dict) -> None:
    out_file.parent.mkdir(parents=True, exist_ok=True)
    with out_file.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record, sort_keys=True) + "\n")


def main() -> None:
    parser = argparse.ArgumentParser(description="Record ground-truth test events on host.")
    parser.add_argument("--run-dir", default=os.path.expanduser("~/time-problem-lab/runs/run_000_baseline"))
    parser.add_argument("--run-id", required=True)
    parser.add_argument("--event-id", required=True)
    parser.add_argument("--seq-num", type=int, required=True)
    parser.add_argument("--event-type", default="state_change")
    parser.add_argument("--source-node", default="emitter")
    parser.add_argument("--fault-profile", default="baseline")
    parser.add_argument("--fault-target", default="none")
    parser.add_argument("--fault-params", default="{}")
    parser.add_argument("--window-ms", type=int, default=500)
    parser.add_argument("--related-ids", default="")
    parser.add_argument("--notes", default="")
    args = parser.parse_args()

    utc_iso, epoch_ns, mono_ns = now_truth()
    try:
        fault_params = json.loads(args.fault_params)
    except json.JSONDecodeError as exc:
        raise SystemExit(f"Invalid --fault-params JSON: {exc}") from exc

    related = [x.strip() for x in args.related_ids.split(",") if x.strip()]

    record = {
        "run_id": args.run_id,
        "event_id": args.event_id,
        "seq_num": args.seq_num,
        "event_type": args.event_type,
        "source_node": args.source_node,
        "t_true_utc": utc_iso,
        "t_true_epoch_ns": epoch_ns,
        "t_true_mono_ns": mono_ns,
        "fault_profile": args.fault_profile,
        "fault_target": args.fault_target,
        "fault_params": fault_params,
        "correlation_window_ms": args.window_ms,
        "expected_related_ids": related,
        "notes": args.notes,
    }

    out_path = Path(args.run_dir) / "ground_truth.jsonl"
    append_event(out_path, record)
    print(json.dumps(record))


if __name__ == "__main__":
    main()