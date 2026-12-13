from pathlib import Path
from playwright.sync_api import sync_playwright
import hashlib, json, os, csv, io, tempfile, time
D=Path(__file__).resolve().parent
html=D/'index.html'; out=D/'QA';out.mkdir(exist_ok=True)
checks=[]
def ck(name,condition):
 assert condition,name
 checks.append(name)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_EXECUTABLE_PATH','/usr/bin/chromium'),headless=True,args=['--no-sandbox'])
 page=b.new_page(viewport={'width':1440,'height':1000},accept_downloads=True);errors=[];requests=[]
 page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda r:requests.append(r.url))
 page.set_content(html.read_text())
 ck('default familiar V2 result',page.locator('#critical').inner_text()=='0.150 K')
 ck('plain-language conflict', 'cannot distinguish' in page.locator('#plainTitle').inner_text())
 page.click('#tryHistory');ck('plain-language pair separation','particular pair is distinguishable' in page.locator('#plainTitle').inner_text())
 page.fill('#e','0.80');ck('reference uncertainty inconclusive','inconclusive' in page.locator('#plainTitle').inner_text());page.click('#reset')
 page.locator('#mapping summary').click()
 def load(text, filename='test.csv', delimiter='auto'):
  if page.locator('#mapping').get_attribute('open') is None: page.locator('#mapping summary').click()
  page.select_option('#delimiter',delimiter)
  page.locator('#mapFile').set_input_files({'name':filename,'mimeType':'text/plain','buffer':text.encode()});page.wait_for_function('document.querySelector("#mapRoles").children.length===7 || document.querySelector("#mapError").textContent.length>0')
 def apply(mapping=None,unit='min'):
  if mapping is not None:
   for i,j in enumerate(mapping):page.select_option('#mapRole'+str(i),str(j))
  page.select_option('#mapUnit',unit);page.check('#alignment');page.click('#mapApply')
 def export_json():
  with page.expect_download() as q:page.click('#json')
  return json.loads(Path(q.value.path()).read_text())
 text='"extra_B_C";"time_s";"base_B_C";"reference_A_C";"comment, extra";"extra_A_C";"reference_B_C";"base_A_C"\r\n75.10;0;75.20;77.00;"row; one";75;77.10;75\r\n77;600;77.3;79.2;"row, two";76;78.8;77\r\n78.3;1200;78.6;81;"row ""three""";78.1;79.2;78.4\r\n'
 load(text);ck('mapping selects seven roles',page.locator('#mapRoles select').count()==7);ck('confirmation required',page.locator('#mapApply').is_disabled())
 apply([1,3,6,7,2,5,0],'s');data=export_json();ck('reordered semicolon mapping exact',data['input_rows_exact']==[[0,7700,7710,7500,7520,7500,7510],[60000,7920,7880,7700,7730,7600,7700],[120000,8100,7920,7840,7860,7810,7830]]);ck('native seconds no conversion',data['units']['time']=='hundredths of second' and page.locator('#ea').inner_text()=='1200 s');ck('provenance',data['import_provenance']['selected_headers']==['time_s','reference_A_C','reference_B_C','base_A_C','base_B_C','extra_A_C','extra_B_C'])
 with page.expect_download() as q:page.click('#summaryExport')
 report=Path(q.value.path()).read_text();ck('readable report includes assumptions and limitations','1200 s' in report and 'D(W)' in report and 'conditional' in report.lower())
 # Invalid reimports leave exactly previous accepted data active.
 header='minute,reference_A_C,reference_B_C,base_A_C,base_B_C,extra_A_C,extra_B_C\n'
 good='0,77,77,75,75,75,75\n1,81,79,76,76,76,76\n'
 for name,body in [('missing value','0,77,77,75,75,75,75\n1,,79,76,76,76,76\n'),('overprecision','0,77.001,77,75,75,75,75\n1,81,79,76,76,76,76\n'),('duplicate time','0,77,77,75,75,75,75\n0,81,79,76,76,76,76\n'),('explicit empty record','0,77,77,75,75,75,75\n,,,,,,\n1,81,79,76,76,76,76\n')]:
  load(header+body);apply();ck(name+' rejected', 'Previous accepted readings' in page.locator('#mapError').inner_text());ck(name+' preserved previous input',export_json()['input_rows_exact']==data['input_rows_exact'])
 load(header+good);apply([0,1,2,3,4,5,5]);ck('duplicate role rejected','distinct' in page.locator('#mapError').inner_text())
 # Wrong-width, oversized, ambiguous header.
 load(header+'0,77,77,75,75,75,75\n1,81,79,76,76,76\n');ck('malformed width rejected',page.locator('#mapRoles select').count()==0 and bool(page.locator('#mapError').inner_text()))
 load(header.replace('extra_B_C','extra_A_C')+good);ck('duplicate headers rejected', 'unique' in page.locator('#mapError').inner_text())
 load(header+''.join(f'{i},77,77,75,75,75,75\n' for i in range(2001)));ck('2,001 rows rejected, no truncation',page.locator('#mapRoles select').count()==0 and bool(page.locator('#mapError').inner_text()))
 # Use synthetic 2,000 row example with a known one-sample crossing, inspect full export.
 big=header+''.join(f'{i},'+('81' if i==1999 else '77')+',77,75,75,75,75\n' for i in range(2000));t=time.monotonic();load(big);apply();result=export_json();elapsed=time.monotonic()-t
 ck('2,000 accepted rows',len(result['input_rows_exact'])==2000);ck('full history coordinate count',next(m for m in result['menus'] if m['menu']=='history')['coordinates']==4000);ck('native last sample',page.locator('#ea').inner_text()=='1999 min');ck('all source rows retained',result['decision_index']==1999)
 page.click('#tryHistory');with_history=export_json();ck('full witness export not truncated',len(with_history['common_observation_exact'])==4000)
 page.click('#reset');page.screenshot(path=str(out/'desktop.png'),full_page=False);page.locator('#engineeringSummary').scroll_into_view_if_needed();page.screenshot(path=str(out/'summary.png'))
 mobile=b.new_page(viewport={'width':390,'height':844},is_mobile=True,has_touch=True,device_scale_factor=1);mobile.set_content(html.read_text());ck('mobile page no overflow',mobile.evaluate('document.documentElement.scrollWidth<=window.innerWidth+1'));mobile.locator('#mapping summary').click();mobile.screenshot(path=str(out/'mobile.png'),full_page=False)
 ck('zero JavaScript exceptions',not errors);ck('zero external requests',not requests)
 b.close()
qa={'version':'3.0.0','html_sha256':hashlib.sha256(html.read_bytes()).hexdigest(),'html_git_blob':hashlib.sha1(f'blob {html.stat().st_size}\0'.encode()+html.read_bytes()).hexdigest(),'checks_passed':len(checks),'checks':checks,'large_csv_local_browser_elapsed_s':round(elapsed,3),'js_errors':errors,'external_requests':requests,'scope':'Local Chromium, synthetic test inputs; not live URL or physical validation'}
(out/'QA_V3.json').write_text(json.dumps(qa,indent=2)+'\n');print(json.dumps(qa,indent=2))
