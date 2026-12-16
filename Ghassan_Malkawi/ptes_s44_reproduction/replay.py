"""Reproduce the PTES expanded precision and timing analyses from verified local projections.
Use prepare_sources.py first for end-to-end original-CSV intake. Never upload generated records.
"""
from pathlib import Path
import hashlib,json,subprocess,sys,os,gzip
P=Path(__file__).resolve().parent
if len(sys.argv)>1:raise SystemExit('Run prepare_sources.py --raw-dir PATH [--download], then replay.py')
assert len(list((P/'source_projection').glob('*.txt')))==4,'Prepare the four exact source projections first'
for d in ['results','timing_results']:
    p=P/d
    if p.exists() and any(p.iterdir()):raise SystemExit(f'Output directory {p} is not empty; use a fresh work copy')
    p.mkdir(exist_ok=True)
env=dict(os.environ,OPENBLAS_NUM_THREADS='1')
for n in ['build_panel.py','design.py','verify_and_timing.py','verify_design.py','certificates.py']:subprocess.run([sys.executable,str(P/'code'/n)],cwd=P,env=env,check=True,stdout=subprocess.DEVNULL)
subprocess.run([sys.executable,str(P/'run_r3.py'),str(P),str(P/'timing_results')],cwd=P,env=env,check=True,stdout=subprocess.DEVNULL)
exp=json.loads((P/'expected_outputs.json').read_text());checks=[]
for group,files in exp.items():
    for name,expected in files.items():
        p=P/('results' if group=='r2' else 'timing_results')/name;h=hashlib.sha256(p.read_bytes()).hexdigest()
        checks.append(dict(group=group,file=name,sha256=h,match=h==expected))
q=json.loads((P/'timing_results/QA.json').read_text());assert q['independent_induced_subgraph_hypothesis_checks']==263350 and q['positive_worst_case_point_checks']==74887 and q['R2_nominal_full_design_stratum_matches']==360
bad=[x for x in checks if not x['match']];(P/'replay_receipt.json').write_text(json.dumps(dict(checks=checks,mismatches=bad,raw_intake_receipt_present=(P/'raw_intake_receipt.json').is_file()),indent=2)+'\n');print(f'{len(checks)-len(bad)}/{len(checks)} exact expected output hashes');assert not bad,bad
