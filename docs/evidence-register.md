# Evidence register

This register maps the published findings to their supporting
experimental records.

## F01: Receiver-order inversion

Paper section: 4.1

Evidence: runs/gap_a_live/

Relevant events: evt_003 and evt_004.

The emitter recorded event 3 approximately 3.093 seconds before
event 4. The observer processed event 4 approximately 15.600
seconds before event 3.

Recorded OBS-EM gaps:

- evt_003: +18694.411 ms
- evt_004: +1.994 ms

This establishes application-level arrival-order inversion across
separate TCP connections.

The mechanism responsible for the full 18.694-second gap was not
independently established.

## F02: Clock-induced timestamp distortion

Paper section: 4.2

Evidence: runs/gap_b_live/

| Event | Clock intervention | OBS-EM (ms) |
| --- | --- | ---: |
| evt_offset_250ms | Advance 250 ms | -249.252 |
| evt_step_neg_500ms | Step back 500 ms | +499.096 |
| evt_step_restored | Restore forward 500 ms | -1.394 |

The restoration changed the recorded gap by 500.490 ms.

These observations establish sensitivity to source-clock adjustments,
rather than independently measured network transit time.

## F03: Temporal association

Paper section: 4.3

Evidence: runs/run_003_false_correlation/

Two events designated unrelated in the experiment were separated
by approximately 42.0 ms in source time.

The correlator produced reciprocal neighbor entries, representing
one distinct event pair.

Their individual OBS-EM gaps were +291.444 ms and +528.276 ms.

The experiment demonstrates the limitations of temporal proximity
as evidence of a process relationship. It does not establish
clock-induced false association.

## F04: Synchronization provenance

Paper section: 4.4

Evidence: runs/gap_c_live/

| Event | OBS-EM (ms) | Within window | Sync check |
| --- | ---: | --- | --- |
| evt_prov_03 | -7.923 | True | True |
| evt_prov_unsynced_04 | -7.864 | True | False |

The gaps differ by 0.059 ms despite different availability of
endpoint synchronization information.

Window membership and synchronization confidence are therefore
separate properties of the correlation output.

The prototype synchronization flag does not independently verify
historical clock accuracy.

## Implementation identity

Reviewed implementation: scripts/correlator_run.py

SHA-256:

d2e1ba3e0090b0429922ae8ad1d93a8788040b9dba3b66643c7387640f8e6545

## Publication

https://www.telemetrilabs.com/research/the-time-problem
