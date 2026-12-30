# Experimental implementation — development checkpoint

The existing `setup/inspect_testbed.sh`, `setup/verify_testbed.sh` and
`setup/install_dependencies.sh` belong to target setup. The latter two
are not required for a local development smoke test.

From the repository root (Ubuntu, Python 3.12):

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m unittest discover -s code/tests -v
python code/harness/run_local_smoke.py
```

The A0 prototype reads `/proc` counter files at a requested 10 Hz by default.
It preserves raw text, reports missing files, records monotonic and UTC timestamps,
read duration, missed schedule slots and optional cgroup counters. It writes
JSONL and a per-run manifest with configuration and raw-data SHA-256 hashes.
Output goes into `code/data/development/<uuid>/`, ignored by Git. No sudo needed.
The initial config uses JSON and the standard library to avoid dependencies;
formal experiment YAML/schema and full provenance remain future work.

The local harness has no workload, injectors, remote control, or fault labels.
Its outputs are software validation only and are not eligible experimental data.
Host-wide counters and output writes may perturb the laptop. Collector timing,
rate, overhead, cgroup paths, disk selection, data streaming, feature extraction,
client measurements and the complete episode protocol require later validation.
