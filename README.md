
# Linux Diagnostic Telemetry Acquisition Duration

## Overview

This final-year research project investigates how the actual acquisition duration of event-driven Linux diagnostic telemetry affects diagnostic quality and measured cost under controlled PostgreSQL workloads.

The study considers normal operation and CPU, scheduler, memory and I/O bottleneck states, using Linux counters, Pressure Stall Information (PSI), eBPF scheduler aggregation and ftrace block-I/O and reclaim tracing.

The objective is to empirically characterise the relationship between acquisition duration and diagnostic quality, and identify the shortest tested acquisition duration, if any, that maintains non-inferior diagnostic quality relative to a longer reference acquisition.

## Research Questions

- **RQ1:** How reliably can cheap Linux counters and pressure metrics, alone and with eBPF scheduler aggregation or ftrace block-I/O and reclaim tracing, distinguish an operationally defined Normal state from CPU, scheduler, memory and I/O bottlenecks under a controlled PostgreSQL workload?

- **RQ2:** How does the diagnostic quality of eBPF scheduler aggregation and ftrace block-I/O and reclaim tracing change with their actual start-to-stop acquisition duration, particularly for the CPU–scheduler and memory–I/O pairs?

- **RQ3:** What is the shortest tested acquisition duration, if any, whose diagnostic quality remains non-inferior to a longer reference acquisition, and how much acquisition time and measured telemetry cost does it avoid?

## Team

| Name | Registration Number |
|---|---|
| Sivasuthan Jeganathan | E/21/386 |
| Kartheepan Ketheeswaran | E/21/214 |

## Supervisor

Dr. Asitha Bandaranayake

## Technologies

- Linux
- PostgreSQL and pgbench
- eBPF
- ftrace
- Python and Bash
- scikit-learn

## Project Status

Experimental implementation in progress.

## Repository Structure

- `code/` - Experimental implementation and analysis.
- `docs/` - Project website and documentation.

## Links

- [Department of Computer Engineering](https://www.ce.pdn.ac.lk/)
- [University of Peradeniya](https://www.pdn.ac.lk/)
