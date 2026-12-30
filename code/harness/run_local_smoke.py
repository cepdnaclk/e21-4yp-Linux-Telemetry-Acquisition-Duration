"""Run a local A0 development check, not a research episode."""
import argparse
import hashlib
import json
import platform
import subprocess
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path

CODE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(CODE / 'collectors' / 'a0'))
from collector import collect


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def git(*args):
    return subprocess.check_output(['git', '-C', str(CODE.parent), *args], text=True).strip()


def save_manifest(path, manifest):
    tmp = path.with_suffix('.tmp')
    tmp.write_text(json.dumps(manifest, indent=2) + '\n')
    tmp.replace(path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--config', type=Path, default=CODE / 'configs' / 'local_smoke.json')
    args = parser.parse_args()
    cfg = json.loads(args.config.read_text())
    if cfg['stage'] != 'development_smoke' or cfg['action_id'] != 'A0':
        raise ValueError('Only local A0 development smoke tests supported')
    episode_id = str(uuid.uuid4())
    run_dir = CODE / 'data' / 'development' / episode_id
    run_dir.mkdir(parents=True, exist_ok=False)
    resolved = run_dir / 'config.json'
    resolved.write_text(json.dumps(cfg, sort_keys=True, indent=2) + '\n')
    manifest_path = run_dir / 'manifest.json'
    raw = run_dir / 'a0.jsonl'
    manifest = dict(episode_id=episode_id, stage=cfg['stage'], host_id=cfg['host_id'],
                    formal_experiment=False, action_id='A0', status='RUNNING',
                    start_utc=datetime.now(timezone.utc).isoformat(),
                    kernel=platform.release(), python=platform.python_version(),
                    config_sha256=sha256(resolved), git_commit=git('rev-parse','HEAD'),
                    git_dirty=bool(git('status','--porcelain')), raw_file=raw.name)
    save_manifest(manifest_path, manifest)
    try:
        result = collect(raw, cfg['duration_s'], cfg['sample_hz'], cfg['workload_cgroup'])
        manifest.update(result)
        manifest['status'] = 'PASS' if result['samples'] and not result['read_errors'] else 'REVIEW'
    except BaseException as exc:
        manifest.update(status='FAILED', error=repr(exc))
        raise
    finally:
        manifest['end_utc'] = datetime.now(timezone.utc).isoformat()
        if raw.exists():
            manifest['raw_sha256'] = sha256(raw)
        save_manifest(manifest_path, manifest)
        print(json.dumps(manifest, indent=2))
        print(f'Run directory: {run_dir}')
    return 0 if manifest['status'] == 'PASS' else 1


if __name__ == '__main__':
    raise SystemExit(main())
