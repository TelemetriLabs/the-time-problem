# Reproduction instructions

## Requirements

Offline correlation requires Python 3.

Chrony is optional for inspecting historical correlation decisions,
but its availability and current tracking state affect the
correlator's provenance output.

Multipass and Linux traffic control are required only for live
experimentation.

## Verify the correlator

From the repository root:

    sha256sum scripts/correlator_run.py

Expected SHA-256:

    d2e1ba3e0090b0429922ae8ad1d93a8788040b9dba3b66643c7387640f8e6545

## Replay archived inputs

Create a separate output directory:

    mkdir -p reproduced

Replay the live transport, clock and provenance datasets:

    for run in gap_a_live gap_b_live gap_c_live; do
        python3 scripts/correlator_run.py \
            --emitter-file "runs/$run/emitter_events.jsonl" \
            --observer-file "runs/$run/observer_events.jsonl" \
            --out-file "reproduced/$run.jsonl" \
            --window-ms 500 \
            --order-by obs_time
    done

Replay the temporal association experiment:

    python3 scripts/correlator_run.py \
        --emitter-file runs/run_003_false_correlation/emitter_events.jsonl \
        --observer-file runs/run_003_false_correlation/observer_events.jsonl \
        --out-file reproduced/run_003.jsonl \
        --window-ms 500 \
        --order-by obs_time

## Expected observations

- Gap A: four distinct event IDs, with evt_004 preceding evt_003
  in observation-time order.
- Gap B: sixteen distinct event IDs, including the documented
  clock-step probes.
- Gap C: twenty distinct event IDs, including two records without
  corresponding observer timestamps.
- run_003: reciprocal temporal neighbor entries for the two events.

## Historical versus regenerated output

Regenerated outputs are not original experimental evidence.

The correlator captures its own current clock state and processing
timestamp during each invocation. Consequently, regenerated
provenance fields and uncertainty scores may differ from historical
outputs.

Compare event IDs, endpoint timestamps, signed gaps, window
decisions and neighbor relationships independently of these
processing-time fields.

Do not overwrite files under runs/.

## Live experimentation

The scripts directory contains recovered experimental instrumentation.

The repository does not currently provide an automated, end-to-end
recreation of every historical laboratory intervention.

Offline replay verifies the correlation logic against archived
inputs. It does not constitute independent replication of the
original live experiments.

Clock manipulation and traffic shaping should only be performed
inside isolated research environments.
