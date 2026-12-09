# Experimental records

This directory preserves the historical experimental datasets,
including preliminary tests, unsuccessful attempts and synthetic
fixtures.

Directory names are retained from the original investigation.
A directory name does not necessarily indicate a successful result.

## Run inventory

| Directory | Classification |
| --- | --- |
| run_000_baseline | Preliminary instrumentation diagnostic |
| run_001_baseline | Preliminary manually triggered baseline |
| run_002_seq_inversion | Unsuccessful inversion attempt |
| run_003_false_correlation | Temporal association experiment |
| run_004_timeline_ambiguity | Preliminary timing variability experiment |
| run_005_true_seq_inversion | Unsuccessful inversion attempt with clock discrepancy |
| run_006_forced_inversion | Deterministic synthetic fixture |
| gap_a_live | Live TCP delivery and arrival-order inversion |
| gap_b_live | Cumulative transport and clock intervention records |
| gap_c_live | Final cumulative dataset with clock provenance |

## Live dataset inventory

| Dataset | Emitter rows | Observer rows | Unique emitter IDs | Unique observer IDs |
| --- | ---: | ---: | ---: | ---: |
| Gap A | 6 | 6 | 4 | 4 |
| Gap B | 19 | 19 | 16 | 16 |
| Gap C | 23 | 21 | 20 | 18 |

## Duplicate identifiers

- run_000: evt_002 occurs twice in the ground-truth records.
- Gap A: evt_001 and evt_002 occur twice in both endpoint logs.
- Gap B: evt_001, evt_002 and evt_drift_01 occur twice in both logs.
- Gap C retains the cumulative duplicates from Gap B.

These records have not been deduplicated.

The final correlator output contains twenty distinct event IDs.

Two events lack corresponding observer records:
evt_prov_01 and evt_prov_02.

## Clock provenance

The standalone clock provenance files in Gap C contain one
record each. They are node-level snapshots and do not contain
event identifiers.

## Diagnostic files

The final correlator input copies under gap_c_live/diagnostics/
were verified to match the recovered endpoint logs byte-for-byte.

Receiver diagnostic logs are retained as supporting material.

## Historical outputs

The original standalone Gap A and Gap B correlation outputs were
not recovered. Their endpoint inputs remain available for replay.

The Gap C correlation output was recovered from the correlator VM.

Any regenerated results must be stored separately.

See ../docs/evidence-register.md for the mapping between these
records and the published findings.
