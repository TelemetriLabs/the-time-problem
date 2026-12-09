# The Time Problem

What timestamp evidence supports in distributed monitoring for
operational technology.

An independent research publication by TelemetriLabs.

**Published:** 9 December 2026

**Research paper:** https://www.telemetrilabs.com/research/the-time-problem <br>
**Research DOI:** [10.5281/zenodo.25020111](https://doi.org/10.5281/zenodo.25020111)

## Overview

This repository contains experimental records, instrumentation and
supporting documentation accompanying The Time Problem.

The investigation examines the integrity of timestamp-based event
correlation and incident reconstruction in distributed monitoring
environments using a controlled three-VM software testbed.

## Principal findings

- Receiver processing order can differ from source event order.
- Source clock adjustments can distort apparent delivery intervals.
- Temporal proximity alone cannot establish causal relationships.
- Correlation-window membership does not establish synchronization
  confidence.

## Repository structure

| Directory | Contents |
| --- | --- |
| scripts/ | Experimental instrumentation and correlation utilities |
| runs/ | Historical experimental records and diagnostic outputs |
| docs/ | Methodology, evidence mapping and reproduction guidance |

## Documentation

- [Methodology](docs/methodology.md)
- [Evidence register](docs/evidence-register.md)
- [Reproduction instructions](docs/reproduction.md)
- [Limitations](docs/limitations.md)
- [Experimental run inventory](runs/README.md)

## Evidence preservation

The experimental records retain duplicate identifiers, unsuccessful
attempts and incomplete observations. These are documented rather
than silently corrected or removed.

The correlator is an experimental research implementation, not a
production monitoring or clock-assurance system.

## About TelemetriLabs

TelemetriLabs conducts independent research and technical evaluation
in industrial control systems and operational technology security.

Independent. Investigative. Evidence-driven.

https://www.telemetrilabs.com

## Licensing

- Software: [MIT License](LICENSES/MIT.txt).
- Research data and documentation: [CC BY 4.0](LICENSES/CC-BY-4.0.txt).

See [LICENSE](LICENSE) for the licensing scope.

## Citation

Citation metadata is available in [CITATION.cff](CITATION.cff).
Please cite the accompanying research publication when using
these materials.

## Evidence integrity

SHA-256 checksums for the archived experimental records and
instrumentation are provided in [SHA256SUMS](SHA256SUMS).

To verify the files from the repository root:

    sha256sum -c SHA256SUMS

The manifest enables verification of file integrity against the
published repository snapshot. It does not independently establish
the authenticity or accuracy of the experimental measurements.
