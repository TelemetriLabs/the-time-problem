#!/usr/bin/env bash
set -euo pipefail

RUN_ID="run_005"
IFACE="eth0"
DELAY_MS="4500"
LOG_FILE="/home/ubuntu/observer_events.jsonl"

cleanup() {
  sudo tc qdisc del dev "$IFACE" root netem 2>/dev/null || true
}
trap cleanup EXIT

rm -f "$LOG_FILE"

# 1. Inject delay before evt_001 (seq 1)
sudo tc qdisc replace dev "$IFACE" root netem delay "${DELAY_MS}ms"

python3 /home/ubuntu/observer_logger.py \
  --run-id "$RUN_ID" \
  --event-id evt_001 \
  --seq-num 1 \
  --event-type stage_start \
  --iface "$IFACE" \
  --notes "${DELAY_MS}ms delay before evt_001" >/dev/null

# 2. Clear delay immediately before evt_002 (seq 2)
cleanup

python3 /home/ubuntu/observer_logger.py \
  --run-id "$RUN_ID" \
  --event-id evt_002 \
  --seq-num 2 \
  --event-type stage_complete \
  --iface "$IFACE" \
  --notes "delay cleared before evt_002" >/dev/null

echo "Wrote $(wc -l < "$LOG_FILE") events to $LOG_FILE"
tc qdisc show dev "$IFACE"
