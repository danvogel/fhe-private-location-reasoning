"""Compare fetched native VM measurements to the same Mac fixture."""
from pathlib import Path
import hashlib, json, uuid
from reference import CASES, fixture, oracle, packed

root = Path(__file__).resolve().parents[1]
reports = root / 'runs/indirect-80'

def check(path, host, case):
    r = json.loads(path.read_text())
    meta = r['fog_metadata']
    d = r['diagnostics']
    rows = fixture(case,80)
    count = oracle(rows)
    conditions = [
        r['runner']==host, r['engine']=='fog', r['verified'], r['twin_agreement'],
        r['witnesses']==80, r['synthetic_case']==case, meta['target']=='FOG',
        str(uuid.UUID(r['job_id']))==meta['job_id'],
        r['score']==r['expected_scalar']==count, packed(rows)==[count]*8,
        d['slots_checked']==32768, 0<=d['max_real_error']<.01,
        0<=d['max_imaginary_residual']<.01,
        r['circuit_sha256']==hashlib.sha256((root/'indirect/candidate.niob').read_bytes()).hexdigest()
    ]
    if not all(conditions): raise ValueError(f'Invalid benchmark {path}')
    return r

def main():
    found=False
    for case in CASES:
        vm=sorted(reports.glob(f'niobium-vm-fog-{case}-*.json'))
        if not vm:continue
        mac=sorted(reports.glob(f'mac-fog-{case}-*.json'))
        a,b=check(mac[-1],'mac',case),check(vm[-1],'niobium-vm',case)
        if a['job_id']==b['job_id'] or a['parameters']!=b['parameters']:
            raise ValueError('Need distinct jobs with matching parameters')
        found=True
        print(f"{case}   {b['score']} matching pairs on both runs   VM job {b['job_id']}")
        print(f"{'Seconds':31} {'Mac':>10} {'VM':>10} {'Mac / VM':>10}")
        for key in ('total_seconds','upload_seconds','independent_encryption_seconds','evaluation_seconds','decryption_seconds'):
            x,y=a['timings'][key],b['timings'][key]
            fmt=lambda z: 'unknown' if z is None else f'{z:.3f}'
            print(f"{key:31} {fmt(x):>10} {fmt(y):>10} {fmt(x/y if x is not None and y else None):>10}")
        print('Evaluation includes transfers. Mac uses Docker. VM uses native processes.')
    if not found:raise SystemExit('No VM Fog report here yet. Try bash indirect/vm.sh fetch.')

if __name__=='__main__':main()
