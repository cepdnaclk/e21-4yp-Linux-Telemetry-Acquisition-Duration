#!/usr/bin/env bash
# Initial functional smoke tests. Run only on the authorized, idle target host.
# No package installation, stress injection, or persistent configuration changes.
set -u
set -o pipefail
export LC_ALL=C

if [[ $EUID -ne 0 ]]; then
    echo 'Run this script on the target with sudo.' >&2
    exit 2
fi

work=$(mktemp -d) || exit 2
trap 'rm -rf -- "$work"' EXIT
fail=0
pending=0

section() { printf '\n===== %s =====\n' "$1"; }
pass() { printf '[PASS] %s\n' "$1"; }
bad() { printf '[FAIL] %s\n' "$1"; fail=$((fail+1)); }
review() { printf '[REVIEW] %s\n' "$1"; pending=$((pending+1)); }

section '1. Environment'
date -Iseconds
uname -r
for tool in perf bpftrace trace-cmd python3; do
    if ! command -v "$tool" >/dev/null 2>&1; then
        echo "Missing required tool: $tool" >&2
        exit 2
    fi
done
perf --version
bpftrace --version
trace-cmd --version

section '2. A0: kernel counters and PSI'
for file in /proc/stat /proc/meminfo /proc/vmstat /proc/diskstats \
    /proc/pressure/cpu /proc/pressure/memory /proc/pressure/io; do
    if [[ -r "$file" ]] && head -n 2 "$file" > "$work/sample" && [[ -s "$work/sample" ]]; then
        pass "$file readable and nonempty"
        cat "$work/sample"
    else
        bad "$file missing, empty or unreadable"
    fi
done

section '3. A1: hardware PMU counters'
if timeout 20s perf stat -x ';' -e cycles,instructions -- \
    python3 -c 'sum(range(2000000))' > "$work/perf.txt" 2>&1; then
    cat "$work/perf.txt"
    if awk -F';' '$1 ~ /^[0-9]+$/ && $1+0>0 {if ($3=="cycles") c=1; if ($3=="instructions") i=1} END {exit !(c&&i)}' "$work/perf.txt"; then
        pass 'Cycles and instructions produced positive counts'
    else
        bad 'Expected positive cycles/instructions counts not confirmed'
    fi
else
    cat "$work/perf.txt"
    bad 'perf stat failed'
fi

section '4. A2: eBPF scheduler aggregation'
if timeout -s INT -k 5s 30s bpftrace -e \
    'tracepoint:sched:sched_switch { @switches = count(); } interval:s:2 { exit(); }' \
    > "$work/bpf.txt" 2>&1; then
    cat "$work/bpf.txt"
    if grep -Eq '^@switches: [1-9][0-9]*' "$work/bpf.txt"; then
        pass 'eBPF attached and counted scheduler events'
    else
        bad 'No positive scheduler event count confirmed'
    fi
else
    cat "$work/bpf.txt"
    bad 'bpftrace execution failed'
fi

section '5. A3/A3s: ftrace recording and decoding'
# Use a fresh named trace buffer. Do not run alongside another tracer.
instance="fyp_verify_$$"
if timeout -s INT -k 5s 45s trace-cmd record -o "$work/trace.dat" \
    -B "$instance" \
    -e sched:sched_switch -e sched:sched_wakeup \
    -e block:block_rq_issue -e block:block_rq_complete \
    -e vmscan:mm_vmscan_direct_reclaim_begin \
    -e vmscan:mm_vmscan_direct_reclaim_end sleep 2 && \
    trace-cmd report -i "$work/trace.dat" > "$work/report.txt" 2> "$work/report.err"; then
    cat "$work/report.err"
    for event in sched_switch sched_wakeup block_rq_issue block_rq_complete \
        mm_vmscan_direct_reclaim_begin mm_vmscan_direct_reclaim_end; do
        count=$(grep -Ec "[[:space:]]${event}:" "$work/report.txt" || true)
        printf '%s: %s decoded records\n' "$event" "$count"
        if [[ $count -gt 0 ]]; then
            pass "$event observed"
        else
            review "$event not observed in idle sample; retest under appropriate workload"
        fi
    done
    if ! grep -Eq '[[:space:]]sched_switch:' "$work/report.txt"; then
        bad 'No scheduler switch records decoded'
    fi
else
    [[ ! -f "$work/report.err" ]] || cat "$work/report.err"
    bad 'trace-cmd record or report failed; inspect tracing state before retrying'
fi

section '6. Cgroup v2 controller availability'
if [[ -r /sys/fs/cgroup/cgroup.controllers ]]; then
    cat /sys/fs/cgroup/cgroup.controllers
    for controller in cpu memory io; do
        if grep -qw "$controller" /sys/fs/cgroup/cgroup.controllers; then
            pass "$controller controller listed"
        else
            bad "$controller controller not listed"
        fi
    done
else
    bad 'cgroup v2 controller list unavailable'
fi
review 'Cgroup accounting and enforcement require a separate functional test'

section '7. Summary'
printf 'Failed checks: %s\nReview items: %s\n' "$fail" "$pending"
echo 'Smoke tests only; not a complete experimental readiness or overhead evaluation.'
if (( fail > 0 )); then exit 1; fi
exit 0
