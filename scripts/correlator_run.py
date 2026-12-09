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
    utc_iso = datetime.datetime.fromtimestamp(
        epoch_ns / 1_000_000_000, tz=datetime.timezone.utc
    ).isoformat(timespec="microseconds")
    return utc_iso, epoch_ns


def get_chrony_snapshot():
    snap = {
        "available": False,
        "stratum": None,
        "leap_status": None,
        "system_time_s": None,
        "last_offset_s": None,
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
        m_sys = re.search(
            r"^System time\s*:\s*([0-9.eE+-]+)\s+seconds\s+(slow|fast)", out, re.M
        )
        if m_sys:
            val = float(m_sys.group(1))
            snap["system_time_s"] = -val if m_sys.group(2) == "slow" else val
        m_last = re.search(
            r"^Last offset\s*:\s*([+-]?[0-9.eE+-]+)\s+seconds", out, re.M
        )
        if m_last:
            snap["last_offset_s"] = float(m_last.group(1))
    except Exception:
        pass
    return snap



def compute_clock_provenance(em_snap, obs_snap, corr_snap):
    snaps = [s for s in (em_snap, obs_snap, corr_snap) if isinstance(s, dict)]
    if not snaps:
        return None, None, False

    bound_ms = 0.0
    any_metric = False
    all_ok = True

    for s in snaps:
        avail = bool(s.get("available"))
        leap = s.get("leap_status")
        if not avail or (leap is not None and leap != "Normal"):
            all_ok = False
            bound_ms += 250.0
        for k in ("system_time_s", "last_offset_s"):
            v = s.get(k)
            if isinstance(v, (int, float)):
                any_metric = True
                bound_ms += abs(float(v)) * 1000.0

    for req in (em_snap, obs_snap):
        if not isinstance(req, dict) or not req.get("available"):
            all_ok = False

    skew_ms = None
    if (
        isinstance(em_snap, dict)
        and isinstance(obs_snap, dict)
        and isinstance(em_snap.get("system_time_s"), (int, float))
        and isinstance(obs_snap.get("system_time_s"), (int, float))
    ):
        skew_ms = round((float(obs_snap["system_time_s"]) - float(em_snap["system_time_s"])) * 1000.0, 3)

    return (
        skew_ms,
        round(bound_ms, 3) if (any_metric or not all_ok) else None,
        all_ok,
    )

def load_jsonl(path_str):
    if not path_str:
        return []
    p = Path(path_str)
    if not p.exists():
        return []
    rows = []
    with p.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def main():
    parser = argparse.ArgumentParser(
        description="Correlate emitter and observer events."
    )
    parser.add_argument("--emitter-file", default="/home/ubuntu/emitter_events.jsonl")
    parser.add_argument("--observer-file", default="/home/ubuntu/observer_events.jsonl")
    parser.add_argument("--gt-file", default="")
    parser.add_argument("--out-file", default="/home/ubuntu/correlated_events.jsonl")
    parser.add_argument("--window-ms", type=int, default=500)
    parser.add_argument(
        "--order-by", choices=["event_time", "obs_time"], default="event_time"
    )
    args = parser.parse_args()

    corr_utc, corr_epoch_ns = now_local()
    corr_chrony = get_chrony_snapshot()
    window_ns = args.window_ms * 1_000_000

    em_rows = load_jsonl(args.emitter_file)
    obs_rows = load_jsonl(args.observer_file)
    gt_rows = load_jsonl(args.gt_file if args.gt_file else None)

    em_by_id = {r["event_id"]: r for r in em_rows if "event_id" in r}
    obs_by_id = {r["event_id"]: r for r in obs_rows if "event_id" in r}
    gt_by_id = {r["event_id"]: r for r in gt_rows if "event_id" in r}

    all_ids = sorted(set(em_by_id) | set(obs_by_id) | set(gt_by_id))
    records = []

    for eid in all_ids:
        em = em_by_id.get(eid)
        obs = obs_by_id.get(eid)
        gt = gt_by_id.get(eid)

        t_em = em.get("t_event_epoch_ns") if em else None
        t_obs = obs.get("t_obs_epoch_ns") if obs else None
        t_gt = gt.get("t_true_epoch_ns") if gt else None

        if args.order_by == "obs_time":
            t_sort = t_obs if t_obs is not None else t_em
        else:
            t_sort = t_em if t_em is not None else t_obs

        gap_obs_em_ms = (
            ((t_obs - t_em) / 1_000_000.0)
            if (t_obs is not None and t_em is not None)
            else None
        )

        window_neighbors = []
        if t_em is not None:
            for other_id, other_em in em_by_id.items():
                if other_id == eid:
                    continue
                other_t = other_em.get("t_event_epoch_ns")
                if other_t is not None and abs(other_t - t_em) <= window_ns:
                    window_neighbors.append(
                        {
                            "event_id": other_id,
                            "dt_ms": round((other_t - t_em) / 1_000_000.0, 3),
                        }
                    )

        em_chrony = (em or {}).get("chrony")
        obs_chrony = (obs or {}).get("chrony")
        clock_skew_ms, clock_bound_ms, clock_sync_ok = compute_clock_provenance(
            em_chrony, obs_chrony, corr_chrony
        )
        rec = {
            "event_id": eid,
            "seq_num": (gt or em or obs or {}).get("seq_num"),
            "event_type": (gt or em or obs or {}).get("event_type"),
            "t_sort_ns": t_sort,
            "t_gt_epoch_ns": t_gt,
            "t_event_epoch_ns": t_em,
            "t_obs_epoch_ns": t_obs,
            "t_corr_epoch_ns": corr_epoch_ns,
            "t_corr_utc": corr_utc,
            "gap_obs_minus_em_ms": (
                round(gap_obs_em_ms, 3) if gap_obs_em_ms is not None else None
            ),
            "clock_skew_obs_minus_em_ms": clock_skew_ms,
            "clock_bound_ms": clock_bound_ms,
            "clock_sync_ok": clock_sync_ok,
            "within_window": (
                (abs(t_obs - t_em) <= window_ns)
                if (t_obs is not None and t_em is not None)
                else None
            ),
            "window_neighbors": window_neighbors,
            "emitter_chrony": em_chrony,
            "observer_chrony": obs_chrony,
            "observer_tc": (obs or {}).get("tc"),
            "correlator_chrony": corr_chrony,
        }
        records.append(rec)

    records.sort(key=lambda r: (r["t_sort_ns"] is None, r["t_sort_ns"] or 0))

    out_path = Path(args.out_file)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8") as f:
        for r in records:
            f.write(json.dumps(r, sort_keys=True) + "\n")

    print(
        f"Correlated {len(records)} events (order_by={args.order_by}, window={args.window_ms}ms) -> {out_path}"
    )
    print(f"{'EVENT_ID':<10} {'SEQ':>4} {'OBS-EM (ms)':>13} {'IN_WIN':>7} {'NEIGHBORS'}")
    print("-" * 64)
    for r in records:
        gap_str = (
            f"{r['gap_obs_minus_em_ms']:+13.3f}"
            if r["gap_obs_minus_em_ms"] is not None
            else f"{'n/a':>13}"
        )
        win_str = str(r["within_window"]) if r["within_window"] is not None else "n/a"
        nbr_str = (
            ", ".join(
                f"{n['event_id']}({n['dt_ms']:+.1f}ms)" for n in r["window_neighbors"]
            )
            or "-"
        )
        print(f"{r['event_id']:<10} {str(r['seq_num']):>4} {gap_str} {win_str:>7} {nbr_str}")


if __name__ == "__main__":
    main()
