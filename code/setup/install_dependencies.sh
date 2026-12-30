#!/usr/bin/env bash
# Initial workload and fault-injection dependencies for the authorized target PC.
set -euo pipefail

if [[ $EUID -ne 0 ]]; then
    echo 'Run on the target PC with sudo.' >&2
    exit 2
fi

source /etc/os-release
if [[ ${ID:-} != ubuntu || ${VERSION_ID:-} != 24.04 ]]; then
    echo 'This script is intended for Ubuntu 24.04 LTS.' >&2
    exit 2
fi

printf '\n===== Refresh package indexes =====\n'
apt-get update

printf '\n===== Install experimental dependencies =====\n'
apt-get install postgresql postgresql-client stress-ng fio

printf '\n===== Installed tool versions =====\n'
psql --version
pgbench --version
stress-ng --version
fio --version

printf '\nDependency installation completed. Database configuration and runtime tests remain separate.\n'
