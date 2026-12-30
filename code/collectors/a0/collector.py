"""A0 prototype: bounded, read-only Linux counter acquisition to JSONL."""
import argparse
import json
import math
import time
from datetime import datetime, timezone
from pathlib import Path

PROC_FILES = ('stat', 'vmstat', 'diskstats', 'schedstat', 'loadavg', 'meminfo',
              'pressure/cpu', 'pressure/memory', 'pressure/io')
CGROUP_FILES = ('cpu.stat', 'memory.stat', 'io.stat', 'cpu.pressure',
                'memory.pressure', 'io.pressure')


def utc_now():
    return datetime.now(timezone.utc).isoformat()


def capture(root, names):
    values, errors = {}, {}
    for name in names:
        try:
            values[name] = (root / name).read_text(encoding='ascii')
        except (OSError, UnicodeError) as exc:
            errors[name] = str(exc)
    return values, errors


def collect(output, duration_s, sample_hz, cgroup=None):
    if not all(math.isfinite(v) and v > 0 for v in (duration_s, sample_hz)):
        raise ValueError('duration and rate must be finite and positive')
    if sample_hz > 100 or duration_s > 3600:
        raise ValueError('prototype limits: 100 Hz and 3600 s')
    period_ns = round(1e9 / sample_hz)
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    count = skipped = error_count = 0
    with output.open('x', encoding='utf-8') as stream:
        start = time.monotonic_ns()
        end = start + round(duration_s * 1e9)
        deadline = start
        while deadline < end:
            delay = deadline - time.monotonic_ns()
            if delay > 0:
                time.sleep(delay / 1e9)
            before = time.monotonic_ns()
            if before >= end:
                skipped += (end - deadline + period_ns - 1) // period_ns
                break
            wall = utc_now()
            proc, errors = capture(Path('/proc'), PROC_FILES)
            cg, cg_errors = capture(Path(cgroup), CGROUP_FILES) if cgroup else ({}, {})
            after = time.monotonic_ns()
            error_count += len(errors) + len(cg_errors)
            record = dict(sample_index=count, wall_utc=wall, monotonic_ns=before,
                          scheduled_ns=deadline, read_duration_ns=after-before,
                          proc=proc, proc_errors=errors, cgroup=cg, cgroup_errors=cg_errors)
            stream.write(json.dumps(record, separators=(',', ':')) + '\n')
            count += 1
            deadline += period_ns
            now = time.monotonic_ns()
            if deadline < now:
                missed = (now - deadline + period_ns - 1) // period_ns
                remaining = max(0, (end - deadline + period_ns - 1) // period_ns)
                skipped += min(missed, remaining)
                deadline += missed * period_ns
        remaining_ns = end - time.monotonic_ns()
        if remaining_ns > 0:
            time.sleep(remaining_ns / 1e9)
    return dict(samples=count, skipped_schedule_slots=skipped, read_errors=error_count,
                elapsed_s=(time.monotonic_ns()-start)/1e9, bytes=output.stat().st_size)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--duration-s', type=float, default=10)
    parser.add_argument('--sample-hz', type=float, default=10)
    parser.add_argument('--cgroup', type=Path)
    args = parser.parse_args()
    result = collect(args.output, args.duration_s, args.sample_hz, args.cgroup)
    print(json.dumps(result))
    return 0 if result['samples'] and not result['read_errors'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
