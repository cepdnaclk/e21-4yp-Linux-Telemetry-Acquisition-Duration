
---
layout: home
permalink: index.html
repository-name: e21-4yp-Linux-Telemetry-Acquisition-Duration
title: Linux Diagnostic Telemetry Acquisition Duration
---

# Linux Diagnostic Telemetry Acquisition Duration

#### Team

- E/21/386, Sivasuthan Jeganathan, [e21386@eng.pdn.ac.lk](mailto:e21386@eng.pdn.ac.lk)
- E/21/214, Kartheepan Ketheeswaran, [e21214@eng.pdn.ac.lk](mailto:e21214@eng.pdn.ac.lk)

#### Supervisor

- Dr. Asitha Bandaranayake, [asithab@eng.pdn.ac.lk](mailto:asithab@eng.pdn.ac.lk)

#### Table of Contents

1. [Abstract](#abstract)
2. [Related Works](#related-works)
3. [Research Questions](#research-questions)
4. [Methodology](#methodology)
5. [Experiment Setup and Implementation](#experiment-setup-and-implementation)
6. [Results and Analysis](#results-and-analysis)
7. [Conclusion](#conclusion)
8. [Publications](#publications)
9. [Links](#links)

---

## Abstract

Linux performance diagnosis relies on telemetry sources that provide different diagnostic information at varying acquisition costs. Although inexpensive system counters can support coarse diagnosis, deeper event-driven kernel telemetry may provide additional evidence for distinguishing confusable performance bottlenecks.

This research investigates how the actual start-to-stop acquisition duration of Linux diagnostic telemetry affects diagnostic quality and measured telemetry cost under controlled PostgreSQL workloads.

The study considers normal operation and CPU, scheduler, memory and I/O bottleneck states. Linux counters and Pressure Stall Information (PSI) establish a diagnostic baseline, while eBPF scheduler aggregation and ftrace block-I/O and reclaim tracing provide deeper kernel-level evidence.

Through controlled experiments, the research aims to characterise the relationship between acquisition duration and diagnostic quality and determine the shortest tested acquisition duration, if any, that maintains non-inferior diagnostic quality relative to a longer reference acquisition.

## Related Works

Our literature review examines three connected areas:

- Linux telemetry information, measured cost and interaction.
- Adaptive and cost-aware telemetry acquisition.
- Observation time and actual acquisition duration.

Existing research demonstrates the diagnostic value of Linux telemetry and establishes several approaches to selective and cost-aware acquisition. However, much of the reviewed work investigates analysis windows, fixed observation periods or previously collected data rather than varying actual start-to-stop telemetry acquisition duration.

Our research focuses on the limited direct empirical evidence concerning acquisition duration and diagnostic quality under controlled Linux host bottleneck states.

## Research Questions

**RQ1 — Characterisation**

How reliably can cheap Linux counters and pressure metrics, alone and with eBPF scheduler aggregation or ftrace block-I/O and reclaim tracing, distinguish an operationally defined Normal state from CPU, scheduler, memory and I/O bottlenecks under a controlled PostgreSQL workload?

**RQ2 — Acquisition-duration effect**

How does the diagnostic quality of eBPF scheduler aggregation and ftrace block-I/O and reclaim tracing change with their actual start-to-stop acquisition duration, particularly for the CPU–scheduler and memory–I/O pairs?

**RQ3 — Shortest sufficient acquisition**

What is the shortest tested acquisition duration, if any, whose diagnostic quality remains non-inferior to a longer reference acquisition, and how much acquisition time and measured telemetry cost does it avoid?

## Methodology

The proposed methodology consists of the following stages:

1. Establish a controlled PostgreSQL workload on a Linux experimental host.
2. Generate and independently verify normal operation and four bottleneck states.
3. Implement inexpensive system-counter and PSI telemetry.
4. Implement eBPF scheduler aggregation and ftrace block-I/O and reclaim tracing.
5. Conduct a pilot study to validate the experimental environment and measurement procedures.
6. Perform repeated experiments at different actual acquisition durations.
7. Extract diagnostic features and evaluate diagnostic quality.
8. Analyse acquisition-duration effects, non-inferiority and measured telemetry costs.

The study adopts an empirical experimental approach rather than proposing a new telemetry acquisition or stopping algorithm.

## Experiment Setup and Implementation

### Proposed Testbed

The experimental architecture consists of two machines:

- A Linux target host running PostgreSQL, controlled bottleneck injectors and telemetry collectors.
- A separate client machine responsible for workload generation, experiment coordination and data collection.

### Experimental States

| State | Description |
| --- | --- |
| Normal | Healthy operation without injected contention |
| CPU | Controlled CPU resource contention |
| Scheduler | Controlled scheduling-related contention or restriction |
| Memory | Controlled memory pressure and reclaim activity |
| I/O | Controlled storage I/O contention |

### Telemetry Mechanisms

| Action | Mechanism |
| --- | --- |
| A0 | Linux system counters and Pressure Stall Information |
| A2 | eBPF scheduler aggregation |
| A3 | ftrace block-I/O and reclaim tracing |

### Technologies

- Linux
- PostgreSQL and pgbench
- Linux cgroups
- eBPF
- ftrace
- Python
- Bash
- scikit-learn

### Current Progress

- Literature review completed.
- Research questions established.
- Experimental target PC allocated.
- Project repository established.
- Testbed specification and experimental implementation pending.

## Results and Analysis

Experimental results will be presented after completing the pilot study and main experimental campaign.

The evaluation will focus on diagnostic quality, acquisition-duration effects, measured telemetry cost and the shortest sufficient acquisition duration.

## Conclusion

The conclusions will be established from the experimental results. The research does not assume that shorter acquisition durations necessarily provide sufficient diagnostic quality.

## Publications

No peer-reviewed publications at this stage.

## Links

- [Project Repository](https://github.com/cepdnaclk/e21-4yp-Linux-Telemetry-Acquisition-Duration)
- [Project Page](https://cepdnaclk.github.io/e21-4yp-Linux-Telemetry-Acquisition-Duration/)
- [Department of Computer Engineering](https://www.ce.pdn.ac.lk/)
- [University of Peradeniya](https://www.pdn.ac.lk/)
