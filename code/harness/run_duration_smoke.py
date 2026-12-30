"""Live A0 duration smoke checks, not formal experiments or cost calibration."""
import json
import sys
import subprocess
import tempfile
from pathlib import Path
CODE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(CODE/'features'))
from a0_features import extract

def main():
    cfg=json.loads((CODE/'configs/local_smoke.json').read_text())
    rows=[]
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)/'config.json'
        for duration in (1,2,5,10,30):
            cfg['duration_s']=duration
            path.write_text(json.dumps(cfg))
            proc=subprocess.run([sys.executable,str(CODE/'harness/run_local_smoke.py'),'--config',str(path)],capture_output=True,text=True)
            if proc.returncode: raise RuntimeError(proc.stdout+proc.stderr)
            run=Path(proc.stdout.rsplit('Run directory: ',1)[1].strip())
            m=json.loads((run/'manifest.json').read_text())
            records=[json.loads(line) for line in (run/'a0.jsonl').open()]
            f=extract(records)
            (run/'features.json').write_text(json.dumps(f,indent=2,allow_nan=False)+'\n')
            rows.append({'requested_s':duration,'samples':m['samples'],'elapsed_s':m['elapsed_s'],'bytes':m['bytes'],'skipped':m['skipped_schedule_slots'],'errors':m['read_errors'],'observed_span_s':f['observed_span_s'],'episode_id':m['episode_id']})
    print(json.dumps(rows,indent=2))
    return 0
if __name__=='__main__': raise SystemExit(main())
