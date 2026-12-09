#!/usr/bin/env python3
import json
from pathlib import Path


def load_jsonl(path: Path) -> list[dict]:
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def main() -> None:
    runs_root = Path.home() / "time-problem-lab/runs"
    run_dirs = sorted(p for p in runs_root.iterdir() if p.is_dir()) if runs_root.exists() else []

    if not run_dirs:
        print(f"No run directories found in {runs_root}")
        return

    print(f"{'RUN_DIR':<28} {'EVENTS':>6} {'MIN_GAP_MS':>11} {'MAX_GAP_MS':>11} {'IN_WIN':>7} {'PAIRS':>6}")
    print("-" * 76)

    for rd in run_dirs:
        corr = load_jsonl(rd / "correlated_events.jsonl")
        gaps = [r["gap_obs_minus_em_ms"] for r in corr if isinstance(r.get("gap_obs_minus_em_ms"), (int, float))]
        in_win_count = sum(1 for r in corr if r.get("within_window") is True)
        neighbor_edges = sum(len(r.get("window_neighbors") or []) for r in corr)

        min_g = f"{min(gaps):+11.1f}" if gaps else f"{'n/a':>11}"
        max_g = f"{max(gaps):+11.1f}" if gaps else f"{'n/a':>11}"
        print(f"{rd.name:<28} {len(corr):>6} {min_g} {max_g} {in_win_count:>7} {neighbor_edges:>6}")


if __name__ == "__main__":
    main()
