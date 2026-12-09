#!/usr/bin/env python3
import argparse
import json
from pathlib import Path


def load_jsonl(path: Path) -> list[dict]:
    if not path.exists():
        return []
    rows = []
    with path.open("r", encoding="utf-8") as f:
        for line_no, line in enumerate(f, start=1):
            line = line.strip()
            if not line:
                continue
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError as exc:
                print(f"[warn] {path}:{line_no} invalid JSON: {exc}")
    return rows


def main() -> None:
    parser = argparse.ArgumentParser(description="Compare ground truth and emitter event timestamps.")
    parser.add_argument("--run-dir", required=True, help="Path to run directory (e.g. .../runs/run_000_baseline)")
    args = parser.parse_args()

    run_dir = Path(args.run_dir)
    gt_rows = load_jsonl(run_dir / "ground_truth.jsonl")
    em_rows = load_jsonl(run_dir / "emitter_events.jsonl")

    gt_by_id = {r["event_id"]: r for r in gt_rows if "event_id" in r}
    em_by_id = {r["event_id"]: r for r in em_rows if "event_id" in r}

    all_ids = sorted(set(gt_by_id) | set(em_by_id))
    if not all_ids:
        print(f"No events found in {run_dir}")
        return

    print(f"Run dir : {run_dir}")
    print(f"Matched : {len(set(gt_by_id) & set(em_by_id))} | GT only: {len(set(gt_by_id) - set(em_by_id))} | Emitter only: {len(set(em_by_id) - set(gt_by_id))}\n")
    print(f"{'EVENT_ID':<10} {'SEQ':>4} {'DELTA_MS (em-gt)':>18} {'CHRONY_SYS_MS':>15} {'STRATUM':>7} {'STATUS'}")
    print("-" * 78)

    for eid in all_ids:
        gt = gt_by_id.get(eid)
        em = em_by_id.get(eid)

        if gt and em:
            delta_ms = (em["t_event_epoch_ns"] - gt["t_true_epoch_ns"]) / 1_000_000.0
            chrony = em.get("chrony") or {}
            sys_s = chrony.get("system_time_s")
            sys_ms_str = f"{sys_s * 1000:+.3f}" if isinstance(sys_s, (int, float)) else "n/a"
            stratum = chrony.get("stratum")
            stratum_str = str(stratum) if stratum is not None else "n/a"
            leap = chrony.get("leap_status") or "unknown"
            seq = gt.get("seq_num", em.get("seq_num", "?"))
            print(f"{eid:<10} {str(seq):>4} {delta_ms:+18.3f} {sys_ms_str:>15} {stratum_str:>7} {leap}")
        elif gt:
            print(f"{eid:<10} {str(gt.get('seq_num', '?')):>4} {'MISSING_EMITTER':>18} {'-':>15} {'-':>7} gt_only")
        else:
            print(f"{eid:<10} {str(em.get('seq_num', '?')):>4} {'MISSING_GT':>18} {'-':>15} {'-':>7} emitter_only")


if __name__ == "__main__":
    main()
