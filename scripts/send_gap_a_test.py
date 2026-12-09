#!/usr/bin/env python3
import json
import os
import socket
import sys
import time
from pathlib import Path

obs_ip = sys.argv[1]
port = int(sys.argv[2]) if len(sys.argv) > 2 else 9100
run_id = sys.argv[3] if len(sys.argv) > 3 else "gap_a_smoke"

t_em_ns = time.time_ns()
event = {
    "run_id": run_id,
    "event_id": "evt_001",
    "seq_num": 1,
    "event_type": "stage_start",
    "source_host": os.uname().nodename,
    "t_event_epoch_ns": t_em_ns,
    "notes": "live tcp delivery smoke test",
}

em_log = Path("/home/ubuntu/emitter_events.jsonl")
with em_log.open("a", encoding="utf-8") as f:
    f.write(json.dumps(event) + "\n")

payload = (json.dumps(event) + "\n").encode("utf-8")
with socket.create_connection((obs_ip, port), timeout=5) as sock:
    sock.sendall(payload)

print(f"Sent {event['event_id']} at t_event_epoch_ns={t_em_ns} to {obs_ip}:{port}")
