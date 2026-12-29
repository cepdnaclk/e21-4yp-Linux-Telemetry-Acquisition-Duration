
#!/usr/bin/env bash

# Linux Diagnostic Telemetry Acquisition Duration
# Testbed capability assessment
# Read-only inspection: no system configuration changes.

set -u

section() {
    printf '\n========================================\n'
    printf '%s\n' "$1"
    printf '========================================\n'
}

section "1. Inspection Information"
date -Iseconds

section "2. Operating System"
cat /etc/os-release

section "3. Linux Kernel"
uname -r
uname -m

section "4. CPU Specifications"
lscpu

section "5. Memory and Swap"
free -h
swapon --show

section "6. Storage"
lsblk -o NAME,SIZE,TYPE,ROTA,TRAN
df -h /

section "7. Virtualisation"
systemd-detect-virt

section "8. Pressure Stall Information (PSI)"

for resource in cpu memory io; do
    if [[ -r "/proc/pressure/$resource" ]]; then
        echo "$resource PSI: Available"
        cat "/proc/pressure/$resource"
    else
        echo "$resource PSI: Unavailable or inaccessible"
    fi
done

section "9. Cgroups"

findmnt -t cgroup,cgroup2

if [[ -r /sys/fs/cgroup/cgroup.controllers ]]; then
    echo "Cgroup v2 controllers:"
    cat /sys/fs/cgroup/cgroup.controllers
else
    echo "Cgroup v2 controllers not accessible"
fi

section "10. eBPF and Kernel Configuration"

if [[ -r /sys/kernel/btf/vmlinux ]]; then
    echo "Kernel BTF: Available"
else
    echo "Kernel BTF: Unavailable or inaccessible"
fi

config="/boot/config-$(uname -r)"
pattern='^(CONFIG_BPF|CONFIG_BPF_SYSCALL|CONFIG_BPF_JIT|CONFIG_BPF_EVENTS|CONFIG_DEBUG_INFO_BTF|CONFIG_FTRACE|CONFIG_TRACING|CONFIG_TRACEPOINTS|CONFIG_PSI|CONFIG_CGROUPS)='

if [[ -r "$config" ]]; then
    grep -E "$pattern" "$config"
elif [[ -r /proc/config.gz ]]; then
    zcat /proc/config.gz | grep -E "$pattern"
else
    echo "Kernel configuration not accessible"
fi

section "11. Ftrace and Tracepoints"

findmnt -t tracefs

trace_dir=""

for directory in /sys/kernel/tracing /sys/kernel/debug/tracing; do
    if [[ -r "$directory/available_events" ]]; then
        trace_dir="$directory"
        break
    fi
done

if [[ -n "$trace_dir" ]]; then
    echo "Readable tracing directory: $trace_dir"

    for event in \
        sched:sched_switch \
        sched:sched_wakeup \
        block:block_rq_issue \
        block:block_rq_complete \
        vmscan:mm_vmscan_direct_reclaim_begin \
        vmscan:mm_vmscan_direct_reclaim_end
    do
        if grep -Fxq "$event" "$trace_dir/available_events"; then
            echo "$event: Available"
        else
            echo "$event: Not found"
        fi
    done
else
    echo "Trace events unavailable or restricted by permissions"
fi

section "12. Installed Software"

for tool in \
    git \
    python3 \
    gcc \
    make \
    clang \
    psql \
    pgbench \
    bpftrace \
    bpftool \
    trace-cmd \
    stress-ng \
    fio \
    perf \
    mpstat \
    iostat \
    pidstat
do
    if command -v "$tool" >/dev/null 2>&1; then
        printf '%-15s Installed\n' "$tool"
    else
        printf '%-15s Not installed\n' "$tool"
    fi
done

section "13. Privilege Information"

if [[ "$EUID" -eq 0 ]]; then
    echo "Running with root privileges"
else
    echo "Running as a non-root user"
    echo "Privileged tracing access requires separate verification"
fi

section "Inspection Completed"

echo "No system configuration changes were performed."
