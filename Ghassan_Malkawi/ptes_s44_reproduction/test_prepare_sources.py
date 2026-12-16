"""Constructed checks only; no measured data or raw archive in this release."""
import csv, tempfile, hashlib
from pathlib import Path
from datetime import datetime, timedelta, timezone
from prepare_sources import project, verify_and_read, density

def fixture(site):
    ht=site.startswith('HT')
    top=(['A_00.25m','A_00.75m','A_02.00m','A_03.00m'] if ht else ['T_16.0','T_15.5','T_14.5','T_13.5'])+['T_top']
    bot=(['A_13.80m','A_12.85m','A_12.00m','A_11.50m'] if ht else ['T_00.5','T_01.5','T_02.5','T_03.0'])+['T_bot']
    header=['time']+top+bot+(['F_top','F_bot'] if ht else ['F_topq','F_bot_n'])
    a=datetime(2020,1,1,tzinfo=timezone.utc); data=[]
    for i in range(14):
        active_top=i in {0,1,2,4,5,6,7,9,10}
        active_bottom=i in {1,2,3,4,5,6,7,8,9,10,11,12,13}
        temperatures=['50.00']*10
        if i==5:temperatures[0]='101'
        factor=1 if ht else density(50.)
        flows=[str(-6*factor if active_top else 0),str(-6*factor if active_bottom else 0)]
        data.append([str(a+timedelta(minutes=10*i))]+temperatures+flows)
    return header,data

for site in ['HT_TEST','DR_TEST']:
    h,d=fixture(site); rows,counts=project(site,h,d)
    assert counts=={'bottom_admitted':1,'top_admitted':1,'top_temperature_incomplete':1,'top_short':1}
    assert [r['start'] for r in rows]==[1,0,4,9]
    assert len(rows[0]['prefix'])==12 and rows[0]['n']==13
    assert len(rows[1]['prefix'])==3 and rows[1]['prefix'][0][0]=='50.00'
    assert rows[2]['invalid']==1 and rows[2]['prefix']==[] and rows[3]['prefix']==[]
    with tempfile.TemporaryDirectory() as td:
        p=Path(td)/'test.csv'
        with p.open('w',newline='') as f:csv.writer(f).writerows([h]+d)
        m=dict(bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest(),rows=len(d),first=d[0][0],last=d[-1][0])
        assert verify_and_read(m,p)==(h,d)
        p.write_bytes(p.read_bytes()+b'\n')
        try:verify_and_read(m,p)
        except ValueError:pass
        else:raise AssertionError('Modified input was admitted')
print('Constructed HT/DR episode, prefix, clock and corruption checks: PASS')
