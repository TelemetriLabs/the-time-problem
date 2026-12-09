#!/usr/bin/env python3
import json
import re
import socket
import subprocess
import time
from pathlib import Path

HOST = "0.0.0.0"
PORT = 9100
OUT_PATH = Path("/home/ubuntu/observer_events.jsonl")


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
        if m := re.search(r"^Stratum\s*:\s*(\d+)", out, re.M):
            snap["stratum"] = int(m.group(1))
        if m := re.search(r"^Leap status\s*:\s*(.+)$", out, re.M):
            snap["leap_status"] = m.group(1).strip()
        if m := re.search(
            r"^System time\s*:\s*([0-9.eE+-]+)\s+seconds\s+(slow|fast)", out, re.M
        ):
            val = float(m.group(1))
            snap["system_time_s"] = -val if m.group(2) == "slow" else val
        if m := re.search(
            r"^Last offset\s*:\s*([+-]?[0-9.eE+-]+)\s+seconds", out, re.M
        ):
            snap["last_offset_s"] = float(m.group(1))
    except Exception:
        pass
    return snap


with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as srv:
    srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    srv.bind((HOST, PORT))
    srv.listen(16)
    print(f"Listening on {HOST}:{PORT} -> {OUT_PATH}", flush=True)

    while True:
        conn, addr = srv.accept()
        with conn, conn.makefile("r", encoding="utf-8") as f:
            for line in f:
                t_obs_ns = time.time_ns()
                obs_chrony = get_chrony_snapshot()
                line = line.strip()
                if not line:
                    continue
                payload = json.loads(line)
                record = {
                    **payload,
                    "t_obs_epoch_ns": t_obs_ns,
                    "peer_ip": addr[0],
                    "transport": "tcp",
                    "chrony": obs_chrony,
                }
                with OUT_PATH.open("a", encoding="utf-8") as out:
                    out.write(json.dumps(record) + "\n")
