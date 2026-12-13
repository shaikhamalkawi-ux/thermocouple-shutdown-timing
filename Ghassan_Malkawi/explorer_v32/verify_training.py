from pathlib import Path
from fractions import Fraction as F
from itertools import product
import csv, json, hashlib, os
from playwright.sync_api import sync_playwright
D=Path(__file__).resolve().parent; QA=D/'QA'; QA.mkdir(exist_ok=True)
header=['minute','reference_A_C','reference_B_C','base_A_C','base_B_C','extra_A_C','extra_B_C']
rows=[['0','77','77.1','75','75.2','75','75.1'],['10','79.2','78.8','77','77.3','76','77'],['20','81','79.2','78.4','78.6','78.1','78.3']]
persistent=[r.copy() for r in rows];persistent[1][5]='76.6'
for name,rr in [('history',rows),('persistent',persistent)]:
 with (D/f'example_{name}.csv').open('w',newline='') as f:csv.writer(f,lineterminator='\n').writerows([header,*rr])
cases=[('base',rows,'base','0.35','0.35',2),('latest',rows,'current','0.35','0.35',2),('full',rows,'history','0.35','0.35',2),('touch',rows,'history','0.50','0.35',2),('persistent',persistent,'history','0.35','0.35',2),('reference',rows,'history','0.35','0.80',2),('early',rows,'base','0.35','0.35',1)]
def events(xs,q,e):
 possible=set()
 for mask in product((False,True),repeat=len(xs)):
  if all(x+e>=q if flag else x-e<q for x,flag in zip(xs,mask)):
   possible.add(next((i for i,v in enumerate(mask) if v),'C'))
 return sorted(possible,key=lambda v:len(xs) if v=='C' else v)
def independent(rr,menu,d,e,h):
 rr=[[F(x) for x in r] for r in rr[:h+1]];d,e=F(d),F(e);q=F(80)
 a,b=events([r[1] for r in rr],q,e),events([r[2] for r in rr],q,e)
 xy=[(r[3],r[4]) for r in rr];
 if menu=='current':xy.append((rr[-1][5],rr[-1][6]))
 if menu=='history':xy.extend((r[5],r[6]) for r in rr)
 bounds=[(max(x-d,y-d),min(x+d,y+d)) for x,y in xy]; gap=max(abs(x-y) for x,y in xy); overlap=all(lo<=hi for lo,hi in bounds)
 x=[r[1] for r in rr];y=[r[2] for r in rr]
 u=max(min(max(x)-q,q-max(y),q-x[0]),min(max(y)-q,q-max(x),q-y[0])); stable=e<u
 return dict(a=a,b=b,coordinates=len(xy),max_gap_K=str(gap),critical_radius_K=str(gap/2),reference_margin_K=str(u),overlap=overlap,strict_stability=stable,strict_conflict=stable and overlap,common_witness=[str(lo) for lo,hi in bounds] if overlap else None)
checks=[];results=[]
def ck(name,ok):
 assert ok,name
 checks.append(name)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_EXECUTABLE_PATH','/usr/bin/chromium'),headless=True,args=['--no-sandbox']); errs=[];req=[]
 def new_page():
  pg=b.new_page(viewport={'width':1440,'height':1000},accept_downloads=True);pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('request',lambda r:req.append(r.url));pg.set_content((D/'index.html').read_text());return pg
 for key,rr,menu,d,e,h in cases:
  page=new_page()
  w=independent(rr,menu,d,e,h);page.select_option('#lesson',key);page.click('#loadLesson')
  with page.expect_download() as download:page.click('#json')
  data=json.loads(Path(download.value.path()).read_text()); z=data['selected']
  ck(key+' exact source rows',data['input_rows_exact']==[[int(F(x)*100) for x in r] for r in rr])
  ck(key+' complete preset',z['menu']==menu and data['decision_index']==h and data['threshold_exact']==8000 and data['input_radius_exact']==int(F(d)*100) and data['reference_radius_exact']==int(F(e)*100))
  ck(key+' event sets',z['a']==w['a'] and z['b']==w['b'])
  ck(key+' geometry',F(z['gap'],100)==F(w['max_gap_K']) and len(z['coordinates'])==w['coordinates'] and z['overlap']==w['overlap'] and F(z['slack'],100)==2*F(d)-F(w['max_gap_K']))
  ck(key+' stability and conflict',z['stable']==w['strict_stability'] and z['conflict']==w['strict_conflict'] and F(z['u'],100)==F(w['reference_margin_K']))
  ck(key+' exact witness',data['common_observation_exact']==([int(F(x)*100) for x in w['common_witness']] if w['overlap'] else None))
  ck(key+' plain result',('cannot distinguish' if w['strict_conflict'] else 'particular pair is distinguishable' if w['strict_stability'] else 'inconclusive') in page.locator('#plainTitle').inner_text())
  ck(key+' expected text','Expected for the loaded training settings' in page.locator('#lessonExpected').inner_text())
  with page.expect_download() as download:page.click('#lessonCSV')
  got=list(csv.reader(Path(download.value.path()).read_text().splitlines()));ck(key+' exact CSV',got[0]==header and [[F(x) for x in r] for r in got[1:]]==[[F(x) for x in r] for r in rr])
  results.append(dict(scenario=key,menu=menu,delta=d,epsilon=e,horizon_min=rr[h][0],**w))
  (QA/f'{key}_certificate.json').write_text(json.dumps(data,indent=2)+'\n');page.close()
 page=new_page()
 # Retain accepted custom records while switching training scenarios.
 page.locator('#editor').evaluate('(el)=>el.open=true');page.fill('#data','0,76,76,74,74,74,74\n5,81,79,78,78,78,78');page.click('#apply');page.select_option('#lesson','full');page.click('#loadLesson');page.select_option('#scenario','custom')
 ck('custom records preserved',page.evaluate('report.input_rows_exact[0][1]===7600 && report.input_rows_exact.length===2'))
 page.select_option('#lesson','full');page.click('#loadLesson');page.locator('#trainingLab').scroll_into_view_if_needed();page.screenshot(path=str(QA/'training_desktop.png'))
 page.locator('#lessonDetails').evaluate('(el)=>el.open=true');page.locator('#lessonDetails').scroll_into_view_if_needed();page.screenshot(path=str(QA/'worked_example.png'))
 mobile=b.new_page(viewport={'width':390,'height':844},is_mobile=True,has_touch=True,device_scale_factor=1);mobile.set_content((D/'index.html').read_text());mobile.select_option('#lesson','persistent');mobile.click('#loadLesson');ck('mobile scenario', 'cannot distinguish' in mobile.locator('#plainTitle').inner_text());ck('mobile no overflow',mobile.evaluate('document.documentElement.scrollWidth<=window.innerWidth+1'));mobile.locator('#trainingLab').scroll_into_view_if_needed();mobile.screenshot(path=str(QA/'training_mobile.png'))
 ck('no browser errors',not errs);ck('no external requests',not req);b.close()
(QA/'scenario_results.json').write_text(json.dumps(results,indent=2)+'\n')
with (D/'scenario_results.csv').open('w',newline='') as f:
 fields=['scenario','menu','delta','epsilon','horizon_min','a','b','coordinates','max_gap_K','critical_radius_K','reference_margin_K','overlap','strict_stability','strict_conflict'];w=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore',lineterminator='\n');w.writeheader();w.writerows(results)
sha=hashlib.sha256((D/'index.html').read_bytes()).hexdigest();(QA/'QA_training.json').write_text(json.dumps(dict(sha256=sha,checks_passed=len(checks),checks=checks,scenarios=len(cases),scope='Synthetic tutorial, exact Fraction and exhaustive binary-event enumeration; no physical validation or human usability study',js_errors=errs,requests=req),indent=2)+'\n');print('PASS',len(checks),'checks',sha)
