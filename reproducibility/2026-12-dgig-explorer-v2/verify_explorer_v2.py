from pathlib import Path
import json
import os, sys, tempfile
from playwright.sync_api import sync_playwright
HTML = Path(sys.argv[1]).resolve() if len(sys.argv)>1 else Path(__file__).resolve().parents[2]/"docs"/"index.html"
P = Path(tempfile.mkdtemp(prefix="dgig-explorer-qa-"))
CHROMIUM = os.environ.get("CHROMIUM_EXECUTABLE_PATH")
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=CHROMIUM,headless=True,args=["--no-sandbox"])
 page=b.new_page(viewport={'width':1440,'height':1000},accept_downloads=True)
 errors=[]; req=[]
 page.on('pageerror',lambda e: errors.append(str(e)))
 page.on('request',lambda r:req.append(r.url))
 page.set_content(HTML.read_text(encoding='utf-8'))
 assert 'Conflict certified' in page.locator('#statusTitle').inner_text()
 assert page.locator('#critical').inner_text()=='0.150 K'
 assert page.locator('#ea').inner_text()=='20 min'
 assert page.locator('#eb').inner_text()=='C'
 assert page.locator('#menus tr').count()==3
 page.screenshot(path=str(P/'desktop.png'),full_page=True)
 page.click('#tryHistory');assert 'pair is separated' in page.locator('#statusTitle').inner_text()
 assert page.locator('#critical').inner_text()=='0.500 K'
 page.fill('#d','0.50');assert 'Conflict certified' in page.locator('#statusTitle').inner_text()
 assert 'touch at equality' in page.locator('#slackNote').inner_text()
 page.fill('#e','0.80');assert 'No strict' in page.locator('#statusTitle').inner_text()
 page.fill('#e','0.35');page.fill('#d','0.35');page.select_option('#scenario','overlap');assert 'Conflict certified' in page.locator('#statusTitle').inner_text()
 page.select_option('#horizon','0');assert 'No strict' in page.locator('#statusTitle').inner_text()
 page.select_option('#horizon','2')
 # export and reparse JSON/CSV
 with page.expect_download() as info: page.click('#json')
 data=json.loads(Path(info.value.path()).read_text()); assert data['selected']['conflict'] and len(data['common_observation_exact'])==6
 with page.expect_download() as info: page.click('#csv')
 assert len(Path(info.value.path()).read_text().splitlines())==7
 page.select_option('#scenario','custom');assert page.locator('#editor').get_attribute('open') is not None
 page.fill('#data','0,79,81,75,75,75,75\n10,79,82,76,76,76,76');page.click('#apply'); assert 'User-supplied' in page.locator('#scope').inner_text()
 # initial crossing B -> no post-start opposing cert
 assert 'No strict' in page.locator('#statusTitle').inner_text()
 page.fill('#data','0,77,77,75,75,75,75\n15.25,79,81,76,76,76,76');page.click('#apply');assert 'Conflict certified' in page.locator('#statusTitle').inner_text();assert 'B event / A censored' in page.locator('#statusDetail').inner_text()
 page.fill('#data','0,77,77,75,75,75,75\n0,79,81,76,76,76,76');page.click('#apply');assert 'strictly increasing' in page.locator('#dataError').inner_text();assert 'Previous accepted readings' in page.locator('#dataError').inner_text()
 page.fill('#d','-1');assert page.locator('#analysis').is_hidden();page.fill('#d','0.35');assert page.locator('#analysis').is_visible()
 page.click('#reset');assert page.locator('#scenario').input_value()=='history';assert 'Conflict certified' in page.locator('#statusTitle').inner_text()
 # Independently enumerate binary possibilities for every trace length 1–3 over values near threshold and error radii.
 result=page.evaluate('''() => {let n=0, menuChecks=0;const equal=(a,b)=>JSON.stringify(a)===JSON.stringify(b);for(let len=1;len<=3;len++){for(let i=0;i<5**len;i++){let a=Array.from({length:len},(_,k)=>Math.floor(i/5**k)%5-2);for(let q=-2;q<=2;q++)for(let e=0;e<=3;e++){let expected=new Set();for(let mask=0;mask<2**len;mask++){let ok=true,first="C";for(let k=0;k<len;k++){let high=(mask>>k)&1;if(high?a[k]+e<q:a[k]-e>=q)ok=false;if(high&&first==="C")first=k;}if(ok)expected.add(first);}let want=[...expected].sort((x,y)=>(x==="C"?len:x)-(y==="C"?len:y));if(!equal(firstSet(a,q,e),want))throw Error("first-set mismatch");n++;}}}for(const rows of Object.values(DEMOS))for(let h=0;h<3;h++)for(let q=7800;q<=8200;q+=20)for(let d=0;d<=100;d+=5)for(let e=0;e<=100;e+=5){let a=analyze(rows,"base",q,d,e,h),b=analyze(rows,"current",q,d,e,h),c=analyze(rows,"history",q,d,e,h);if(a.gap>b.gap||b.gap>c.gap||c.conflict&&!b.conflict||b.conflict&&!a.conflict)throw Error("menu nesting");for(const x of [a,b,c]){if(x.overlap!==x.coordinates.every(r=>r.lo<=r.hi)||x.stable&&!x.exactOpposing)throw Error("strict certificate mismatch");}menuChecks++;}return {exact_event_set_cases:n,nested_menu_configurations:menuChecks};}''')
 assert not errors,errors
 assert all(u.startswith('file:') for u in req),req
 mobile=b.new_page(viewport={'width':390,'height':844},is_mobile=True,has_touch=True,device_scale_factor=1)
 mobile.set_content(HTML.read_text(encoding='utf-8'));assert 'Conflict certified' in mobile.locator('#statusTitle').inner_text()
 assert mobile.evaluate('document.documentElement.scrollWidth<=window.innerWidth+1')
 mobile.screenshot(path=str(P/'mobile.png'),full_page=True)
 result.update(browser='Chromium',ui_integration='PASS',json_csv_export='PASS',custom_input_and_invalid_input='PASS',mobile_no_document_overflow='PASS',external_network_requests=0,js_errors=errors)
 (P/'QA.json').write_text(json.dumps(result,indent=2)+'\n')
 print(json.dumps(result,indent=2));b.close()
