#!/usr/bin/env python3
import argparse
import datetime
import json
import re
import subprocess
import time
from pathlib import Path


def now_local():
    epoch_ns = time.time_ns()
    mono_ns = time.monotonic_ns()
    utc_iso = datetime.datetime.fromtimestamp(
        epoch_ns / 1_000_000_000, tz=datetime.timezone.utc
    ).isoformat(timespec="microseconds")
    return utc_iso, epoch_ns, mono_ns


def get_chrony_snapshot() -> dict:
    snap = {
        "available": False,
        "stratum": None,
        "leap_status": None,
        "system_time_s": None,
        "last_offset_s": None,
        "rms_offset_s": None,
        "frequency_ppm": None,
    }
    try:
        res = subprocess.run(
            ["chronyc", "tracking"],
            capture_output=True,
            text=True,
            timeout=2,
            check=False,
        )
        if res.returncode != 0 or not res.stdout:
            return snap

        out = res.stdout
        snap["available"] = True

        m_stratum = re.search(r"^Stratum\s*:\s*(\d+)", out, re.M)
        if m_stratum:
            snap["stratum"] = int(m_stratum.group(1))

        m_leap = re.search(r"^Leap status\s*:\s*(.+)$", out, re.M)
        if m_leap:
            snap["leap_status"] = m_leap.group(1).strip()

        m_sys = re.search(r"^System time\s*:\s*([0-9.eE+-]+)\s+seconds\s+(slow|fast)", out, re.M)
        if m_sys:
            val = float(m_sys.group(1))
            snap["system_time_s"] = -val if m_sys.group(2) == "slow" else val

        m_last = re.search(r"^Last offset\s*:\s*([+-]?[0-9.eE+-]+)\s+seconds", out, re.M)
        if m_last:
            snap["last_offset_s"] = float(m_last.group(1))

        m_rms = re.search(r"^RMS offset\s*:\s*([+-]?[0-9.eE+-]+)\s+seconds", out, re.M)
        if m_rms:
            snap["rms_offset_s"] = float(m_rms.group(1))

        m_freq = re.search(r"^Frequency\s*:\s*([+-]?[0-9.eE+-]+)\s+ppm", out, re.M)
        if m_freq:
            snap["frequency_ppm"] = float(m_freq.group(1))
    except Exception:
        pass
    return snap


def get_tc_snapshot(iface: str) -> dict:
    info = {
        "iface": iface,
        "netem_active": False,
        "qdisc_raw": "",
    }
    try:
        res = subprocess.run(
            ["tc", "qdisc", "show", "dev", iface],
            capture_output=True,
            text=True,
            timeout=2,
            check=False,
        )
        raw = (res.stdout or "").strip()
        info["qdisc_raw"] = raw
        if "netem" in raw:
            info["netem_active"] = True
    except Exception:
        pass
    return info


def append_event(out_file: Path, record: dict) -> None:
    out_file.parent.mkdir(parents=True, exist_ok=True)
    with out_file.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record, sort_keys=True) + "\n")


def main() -> None:
    parser = argparse.ArgumentParser(description="Record observation timestamps on observer.")
    parser.add_argument("--out-file", default="/home/ubuntu/observer_events.jsonl")
    parser.add_argument("--run-id", required=True)
    parser.add_argument("--event-id", required=True)
    parser.add_argument("--seq-num", type=int, required=True)
    parser.add_argument("--event-type", default="state_change")
    parser.add_argument("--iface", default="enp0s1")
    parser.add_argument("--t-event-epoch-ns", type=int, default=None)
    parser.add_argument("--notes", default="")
    args = parser.parse_args()

    utc_iso, epoch_ns, mono_ns = now_local()
    chrony_snap = get_chrony_snapshot()
    tc_snap = get_tc_snapshot(args.iface)

    transit_ns = (epoch_ns - args.t_event_epoch_ns) if args.t_event_epoch_ns is not None else None

    record = {
        "run_id": args.run_id,
        "event_id": args.event_id,
        "seq_num": args.seq_num,
        "event_type": args.event_type,
        "observer_node": "observer",
        "t_obs_utc": utc_iso,
        "t_obs_epoch_ns": epoch_ns,
        "t_obs_mono_ns": mono_ns,
        "t_event_epoch_ns": args.t_event_epoch_ns,
        "observed_gap_ns": transit_ns,
        "chrony": chrony_snap,
        "tc": tc_snap,
        "notes": args.notes,
    }

    append_event(Path(args.out_file), record)
    print(json.dumps(record))


if __name__ == "__main__":
    main()
