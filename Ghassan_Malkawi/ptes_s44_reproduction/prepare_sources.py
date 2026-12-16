"""Acquire exact provider CSVs and regenerate admitted prefix projections locally.
Original and derived observations are NOT included in this source-only distribution.
Run only on authorized inputs and retain the provider terms. No source rewriting.
"""
from pathlib import Path
from collections import Counter
import argparse,csv,datetime as dt,hashlib,json,math,urllib.request
P=Path(__file__).resolve().parent
SOURCES=json.loads((P/'sources.json').read_text())
def digest(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def number(x):
    try:return float(x)
    except ValueError:return float('nan')
def density(t):return 999.85+.05332*t-.007564*t**2+4.323e-5*t**3-1.673e-7*t**4+2.447e-10*t**5
def project(site,header,data):
    ht=site.startswith('HT'); cols={'top':(['A_00.25m','A_00.75m','A_02.00m','A_03.00m'] if ht else ['T_16.0','T_15.5','T_14.5','T_13.5'])+['T_top'],'bottom':(['A_13.80m','A_12.85m','A_12.00m','A_11.50m'] if ht else ['T_00.5','T_01.5','T_02.5','T_03.0'])+['T_bot']}
    entries=[];counts=Counter()
    for branch in ['bottom','top']:
        idx=[header.index(c) for c in cols[branch]];fi=header.index(('F_top' if branch=='top' else 'F_bot') if ht else ('F_topq' if branch=='top' else 'F_bot_n'))
        flags=[]
        for row in data:
            q=number(row[fi]);q=q if ht else q/density(number(row[idx[-1]]));flags.append(math.isfinite(q) and q< -5)
        changes=[i for i,(a,b) in enumerate(zip([False]+flags,flags+[False])) if a!=b]
        for a,b in zip(changes[::2],changes[1::2]):
            n=b-a;invalid=sum(not all(0<=number(row[j])<=100 for j in [idx[0],idx[-1]]) for row in data[a:b]);status='short' if n<3 else 'temperature_incomplete' if invalid else 'admitted';counts[branch+'_'+status]+=1
            prefix=[[row[j] for j in idx] for row in data[a:min(b,a+12)]] if status=='admitted' else []
            entries.append(dict(branch=branch,start=a,n=n,status=status,invalid=invalid,start_time=data[a][0],end_time=data[b-1][0],prefix=prefix))
    return entries,dict(counts)
def verify_and_read(meta,src):
    if not src.exists() or src.stat().st_size!=meta['bytes'] or digest(src)!=meta['sha256']:raise ValueError(f"Source byte identity mismatch: {src}")
    with src.open(encoding='utf-8-sig',newline='') as f:reader=csv.reader(f);header=next(reader);data=list(reader)
    assert len(data)==meta['rows'] and all(len(r)==len(header) for r in data)
    times=[dt.datetime.fromisoformat(r[0]) for r in data];assert all((b-a).total_seconds()==600 for a,b in zip(times,times[1:]));assert data[0][0]==meta['first'] and data[-1][0]==meta['last']
    return header,data
def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--raw-dir',type=Path,required=True);ap.add_argument('--download',action='store_true',help='Obtain missing inputs directly from pinned provider revisions (about 176 MB)');args=ap.parse_args();args.raw_dir.mkdir(parents=True,exist_ok=True);out=P/'source_projection';out.mkdir(exist_ok=True);receipt=[]
    for m in SOURCES:
        src=args.raw_dir/Path(m['path']).name
        if not src.exists() and args.download:
            tmp=src.with_suffix('.csv.part');assert not tmp.exists(),tmp
            try:
                with urllib.request.urlopen(m['download_url'],timeout=120) as r,tmp.open('wb') as f:
                    while block:=r.read(1<<20):f.write(block)
                if tmp.stat().st_size!=m['bytes'] or digest(tmp)!=m['sha256']:raise ValueError('Downloaded bytes mismatch: '+m['site'])
                tmp.rename(src)
            finally:
                if tmp.exists():tmp.unlink()
        header,data=verify_and_read(m,src);rows,counts=project(m['site'],header,data);assert counts==m['counts'],(m['site'],counts)
        body='\n'.join(json.dumps(e,separators=(',',':'),ensure_ascii=False) for e in rows);assert hashlib.sha256(body.encode()).hexdigest()==m['body_sha256'],m['site']
        meta={k:v for k,v in m.items() if k not in ['provider_commit','download_url']};(out/('SOURCE_PROJECTION_'+m['site']+'.txt')).write_text(json.dumps(meta,separators=(',',':'),ensure_ascii=False)+'\n'+body+'\n',encoding='utf-8')
        receipt.append(dict(site=m['site'],source_sha256=m['sha256'],body_sha256=m['body_sha256'],rows=len(data),episodes=len(rows)))
        print(m['site'],'source and projection hashes PASS')
    assert sum(a['rows'] for a in receipt)==209232 and sum(a['episodes'] for a in receipt)==2935
    (P/'raw_intake_receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print('Raw intake and exact projection-body checks PASS')
if __name__=='__main__':main()
