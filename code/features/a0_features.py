"""Development A0 window features. Missing/reset counters remain null."""
import argparse
import json
from pathlib import Path
from statistics import mean


def kv(text):
    out = {}
    for line in text.splitlines():
        p = line.split()
        if len(p) >= 2:
            try: out[p[0].rstrip(':')] = int(p[1])
            except ValueError: pass
    return out


def cpu(text):
    for line in text.splitlines():
        p = line.split()
        if p and p[0] == 'cpu':
            try: return list(map(int, p[1:9]))
            except ValueError: return []
    return []


def pressure(text, kind):
    for line in text.splitlines():
        p = line.split()
        if p and p[0] == kind:
            for v in p[1:]:
                if v.startswith('total='):
                    try: return int(v[6:])
                    except ValueError: return None
    return None


def delta(a, b):
    return b-a if a is not None and b is not None and b >= a else None


def rate(a, b, elapsed):
    d = delta(a, b)
    return None if d is None else d/elapsed


def extract(records):
    if len(records) < 2: raise ValueError('At least two samples required')
    ts = [r['monotonic_ns'] for r in records]
    if any(b <= a for a,b in zip(ts,ts[1:])): raise ValueError('Non-increasing timestamps')
    t = (ts[-1]-ts[0])/1e9
    first,last = records[0]['proc'],records[-1]['proc']
    out = {'observed_span_s':t, 'samples':len(records)}
    a,b = cpu(first.get('stat','')),cpu(last.get('stat',''))
    d = [delta(x,y) for x,y in zip(a,b)]
    total = sum(d) if len(d)==8 and all(x is not None for x in d) else 0
    out['cpu_busy_fraction'] = (total-d[3]-d[4])/total if total else None
    out['cpu_iowait_fraction'] = d[4]/total if total else None
    for name in ('ctxt','processes'):
        out[name+'_per_s'] = rate(kv(first.get('stat','')).get(name),kv(last.get('stat','')).get(name),t)
    for name in ('procs_running','procs_blocked'):
        vals = [kv(r['proc'].get('stat','')).get(name) for r in records]
        out[name+'_mean'] = mean(vals) if all(x is not None for x in vals) else None
    for resource in ('cpu','memory','io'):
        for kind in ('some','full'):
            key='pressure/'+resource
            v=rate(pressure(first.get(key,''),kind),pressure(last.get(key,''),kind),t)
            out[f'psi_{resource}_{kind}_fraction']=None if v is None else v/1e6
    for name in ('pgmajfault','pgscan_direct','pgscan_kswapd','pgsteal_direct','pgsteal_kswapd','workingset_refault_file','workingset_refault_anon','pswpin','pswpout'):
        out[name+'_per_s']=rate(kv(first.get('vmstat','')).get(name),kv(last.get('vmstat','')).get(name),t)
    vals=[kv(r['proc'].get('meminfo','')).get('MemAvailable') for r in records]
    out['mem_available_kib_mean']=mean(vals) if all(x is not None for x in vals) else None
    return out


def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('raw',type=Path); args=p.parse_args()
    records=[json.loads(line) for line in args.raw.open()]
    print(json.dumps(extract(records),indent=2,allow_nan=False))

if __name__=='__main__': main()
