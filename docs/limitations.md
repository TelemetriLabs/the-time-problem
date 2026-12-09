# Research limitations

## Experimental environment

The testbed consisted of general-purpose virtual machines and
application-level TCP instrumentation.

The investigation did not measure physical PLC behavior, fieldbus
timing, hardware timestamping or physical process response.

## Timestamp accuracy

The live experiments did not establish an independently calibrated
per-event UTC reference across all nodes.

OBS-EM includes relative clock error, connection establishment,
delivery and application processing.

It must not be interpreted as pure network latency.

## Delivery inversion

The observed inversion occurred across separate TCP connections.

It does not demonstrate packet reordering within a single TCP
stream. The full delay observed for evt_003 remains unresolved.

## Drift and holdover

The short slew and holdover experiments did not independently
quantify clock-rate error or accumulated drift.

## Correlation semantics

Temporal neighbor relationships establish proximity under the
implemented rule, rather than causality.

The selected experiments do not establish a universally safe
correlation-window width.

## Clock provenance

Chrony tracking snapshots were collected at different instants.

The calculated endpoint offset difference is derived from reported
tracking estimates, not an independently verified relative clock
measurement.

The clock_bound_ms field is an experimental heuristic.

Missing endpoint snapshots can produce a smaller numerical score
than explicitly unavailable snapshots. Its values have not been
validated as uncertainty bounds.

## Record handling

The correlator retains the last occurrence of each event ID within
each input file.

Repeated identifiers and missing observations remain in the
historical evidence. Distinct correlated IDs must not be interpreted
as total transmission attempts.

## Generalizability

The findings demonstrate specific mechanisms and outcomes in the
studied implementation. They do not establish their prevalence
across industrial monitoring deployments.
