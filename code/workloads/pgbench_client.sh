#!/usr/bin/env bash
# Development client only. Requires an already initialized dedicated database.
set -euo pipefail
if [[ $# != 5 ]]; then echo "Usage: $0 HOST DATABASE USER RATE DURATION_SECONDS" >&2; exit 2; fi
host=$1 db=$2 user=$3 rate=$4 seconds=$5
[[ $db == fyp_bench ]] || { echo 'Use dedicated fyp_bench database only' >&2; exit 2; }
[[ $rate =~ ^[1-9][0-9]{0,3}$ && $seconds =~ ^[1-9][0-9]{0,2}$ ]] || exit 2
(( seconds <= 120 )) || exit 2
umask 077
out=$(mktemp -d "${TMPDIR:-/tmp}/fyp-pgbench.XXXXXXXX")
echo "Client logs: $out"
# No password in arguments; use interactive prompt or authorized .pgpass.
pgbench -h "$host" -U "$user" -c 4 -j 2 -T "$seconds" -R "$rate" -l --log-prefix="$out/transactions" "$db" | tee "$out/summary.txt"
