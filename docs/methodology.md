# Experimental methodology

## Testbed

The investigation used three Multipass virtual machines.

| Node | Function |
| --- | --- |
| emitter | Event generation and source timestamping |
| observer | Event observation and receiver timestamping |
| correlator | Offline event matching, ordering and correlation |

The environment used Python, TCP, Chrony and Linux traffic control.

## Event collection

The preliminary experiments invoked source and observer loggers
separately. Later experiments introduced actual TCP delivery between
the emitter and observer.

The live emitter recorded its wall-clock timestamp before opening
a new TCP connection for each event. The observer timestamped the
complete JSON line during user-space processing.

Events were retained as structured JSONL records.

## Experimental conditions

The investigation examined:

- Unfaulted TCP delivery.
- Emitter-side egress delay using tc netem.
- Application-level arrival-order inversion.
- Controlled source clock offsets and steps.
- Gradual clock correction and short synchronization interruptions.
- Availability of clock synchronization metadata.

The gradual correction and holdover experiments did not establish
independently measured clock drift rates.

## Correlation

The final correlator joins records by event_id and retains the last
occurrence of each identifier in each input file.

The individual correlation window evaluates the absolute difference
between source and observation timestamps against an inclusive
500 ms threshold.

Neighbor selection instead compares source timestamps between
different events.

Observation-time sorting falls back to source time when an
observation timestamp is missing.

## Clock provenance

Chrony tracking snapshots were introduced during the later
experiments to expose synchronization information alongside event
timestamps.

The snapshots were collected near event capture, rather than
simultaneously against an independently calibrated reference.

The correlator also captures its own tracking state at processing
time.

The experimental clock_bound_ms field is an unvalidated heuristic
and must not be interpreted as a guaranteed timestamp error bound.

## Publication

https://www.telemetrilabs.com/research/the-time-problem
