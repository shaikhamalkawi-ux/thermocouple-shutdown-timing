"""Local software checks. Malformed ZIP/XML fixtures are deliberate protocol tests, not measured data."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED, ZIP_STORED
import xml.etree.ElementTree as ET, io, hashlib, json, copy, csv
from fractions import Fraction as F
from playwright.sync_api import sync_playwright
D=Path(__file__).resolve().parent; QA=D/'QA'; QA.mkdir(exist_ok=True)
original=(D/'DGIG_Excel_Input_Template.xlsx').read_bytes(); html=(D/'index.html').read_text(); NS='http://schemas.openxmlformats.org/spreadsheetml/2006/main'; X=lambda s:'{'+NS+'}'+s
with ZipFile(io.BytesIO(original)) as z: original_parts={n:z.read(n) for n in z.namelist()}
S='xl/worksheets/sheet1.xml'; original_tree=ET.fromstring(original_parts[S]); headers=['minute','reference_A_C','reference_B_C','base_A_C','base_B_C','extra_A_C','extra_B_C']; rows=[[0,7700,7710,7500,7520,7500,7510],[1000,7920,7880,7700,7730,7600,7700],[2000,8100,7920,7840,7860,7810,7830]]
def get(t,ref):return next(c for c in t.iter(X('c')) if c.get('r')==ref)
def val(t,ref,v):get(t,ref).find(X('v')).text=str(v)
def pack(parts,compression=ZIP_DEFLATED):
 b=io.BytesIO()
 with ZipFile(b,'w',compression=compression) as z:
  for n,v in parts.items():z.writestr(n,v)
 return b.getvalue()
def change(fn,other=None,compression=ZIP_DEFLATED):
 parts=original_parts.copy();t=copy.deepcopy(original_tree);fn(t);parts[S]=ET.tostring(t,encoding='utf-8',xml_declaration=True)
 if other:other(parts)
 return pack(parts,compression)
def large(n):
 def fn(t):
  sd=t.find(X('sheetData'));hd=copy.deepcopy(sd[0]);sd.clear();sd.append(hd)
  for i in range(n):
   row=ET.SubElement(sd,X('row'),r=str(i+2));v=[i,81 if i==n-1 else 77,77,75,75,75,75]
   for k,x in zip('ABCDEFG',v):ET.SubElement(ET.SubElement(row,X('c'),r=k+str(i+2),t='n'),X('v')).text=str(x)
 return change(fn)
def shared(t):
 for i,k in enumerate('ABCDEFG'):
  c=get(t,k+'1');c.set('t','s');c.find(X('v')).text=str(i)
def shared_other(parts):
 t=ET.Element(X('sst'),count='7',uniqueCount='7');
 for h in headers:ET.SubElement(ET.SubElement(t,X('si')),X('t')).text=h
 parts['xl/sharedStrings.xml']=ET.tostring(t,encoding='utf-8',xml_declaration=True)
def inline(t):
 for k in 'ABCDEFG':
  c=get(t,k+'1');v=c.find(X('v'));value=v.text;c.remove(v);c.set('t','inlineStr');ET.SubElement(ET.SubElement(c,X('is')),X('t')).text=value

def date_style(t,parts):
 pass

def date_parts(parts):
 t=ET.fromstring(parts['xl/styles.xml']);x=t.find(X('cellXfs'))[16];x.set('numFmtId','14');parts['xl/styles.xml']=ET.tostring(t,encoding='utf-8')

def missing_row(t):
 sd=t.find(X('sheetData'));sd.remove(sd[2])
def missing_cell(t):
 row=t.find(X('sheetData'))[2];row.remove(get(t,'B3'))
def extra_cell(t):ET.SubElement(ET.SubElement(t.find(X('sheetData'))[2],X('c'),r='H3',t='n'),X('v')).text='5'
def formula(t):ET.SubElement(get(t,'B3'),X('f')).text='79+0.2'
def wrong_type(t):get(t,'B3').set('t','str')
def duplicate_cell(t):t.find(X('sheetData'))[2].append(copy.deepcopy(get(t,'B3')))
def rename_sheet(parts):
 t=ET.fromstring(parts['xl/workbook.xml']);next(x for x in t.iter(X('sheet')) if x.get('name')=='Readings').set('name','Other');parts['xl/workbook.xml']=ET.tostring(t,encoding='utf-8')
def extra_macros(parts):parts['xl/vbaProject.bin']=b'not a macro, synthetic rejection fixture'
def invalid_crc():
 b=bytearray(original);p=b.find(b'PK\x01\x02');assert p>0
 # central-directory CRC, local header mismatch (or final checksum if descriptor is used)
 b[p+16]^=1;return bytes(b)
def too_expanded(parts):parts['xl/extra.xml']=b'A'*8_000_001
cases=[('missing row',change(missing_row),'Missing value or row'),('missing cell',change(missing_cell),'Missing value or row'),('wrong header',change(lambda t:val(t,'A1','time')),'original seven headers'),('formula with cache',change(formula),'Formulas are not supported'),('numeric as text',change(wrong_type),'literal numeric cells'),('date format',change(lambda t:None,date_parts),'plain Number formatting'),('overprecision',change(lambda t:val(t,'B3','79.201')),'two decimal places'),('duplicate time',change(lambda t:val(t,'A3','0')),'increase strictly'),('out of range',change(lambda t:val(t,'B3','1001')),'outside the allowed range'),('extra field',change(extra_cell),'only the seven template columns'),('duplicate cell',change(duplicate_cell),'duplicate worksheet cell'),('wrong sheet',change(lambda t:None,rename_sheet),'worksheet named Readings'),('macro-like part',change(lambda t:None,extra_macros),'Macros'),('damaged ZIP',invalid_crc(),'checksum mismatch'),('not a workbook',b'not a workbook','Not a readable'),('empty file',b'','nonempty'),('oversize archive',b'Z'*2_000_001,'at most 2 MB'),('expansion cap',change(lambda t:None,too_expanded),'oversized'),('2,001 rows',large(2001),'2,000-row limit')]
checks=[]; errors=[]; requests=[]; reject_results=[]
def ck(label,b):assert b,label;checks.append(label)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox'])
 def new(mobile=False):
  pg=b.new_page(viewport={'width':390 if mobile else 1440,'height':844 if mobile else 1000},accept_downloads=True);pg.on('pageerror',lambda e:errors.append(str(e)));pg.on('request',lambda r:requests.append(r.url));pg.set_content(html);return pg
 def load(pg,data,name='edited.xlsx'):
  pg.set_input_files('#excelFile',{'name':name,'mimeType':'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet','buffer':data});pg.wait_for_function('!document.getElementById("excelStatus").textContent.includes("Checking Readings")');return pg.locator('#excelStatus').inner_text()
 def accept(pg):pg.check('#excelConfirm');pg.click('#excelApply');return pg.evaluate('report')
 pg=new();
 with pg.expect_download() as d:pg.click('#downloadXlsx')
 got=Path(d.value.path()).read_bytes();ck('embedded download bytes identical',got==original);ck('download name',d.value.suggested_filename=='DGIG_Excel_Input_Template.xlsx')
 ck('default synthetic case',pg.evaluate('report.scenario')=='history');baseline=pg.evaluate('report');msg=load(pg,got);ck('preview exact row count','3 rows checked' in msg);ck('preview three rows',pg.locator('#excelPreviewRows tr').count()==3);ck('confirmation required',pg.locator('#excelApply').is_disabled());ck('no activation before confirmation',pg.evaluate('report')==baseline)
 pg.locator('#excelLab').scroll_into_view_if_needed();pg.screenshot(path=str(QA/'excel_preview_desktop.png'));z=accept(pg);ck('all workbook numbers exact',z['input_rows_exact']==rows);ck('provenance',z['import_provenance']['type']=='xlsx_template' and z['import_provenance']['sheet']=='Readings' and z['import_provenance']['source_row_count']==3);ck('active row count','User-supplied pair · 3 input rows' in pg.locator('#summaryData').inner_text());ck('default conflict',z['selected']['conflict']);ck('original contract preserved',z['threshold_exact']==8000 and z['input_radius_exact']==35 and z['reference_radius_exact']==35)
 pg.click('#tryHistory');z=pg.evaluate('report');ck('full history separates','particular pair is distinguishable' in pg.locator('#plainTitle').inner_text() and z['selected']['gap']==100 and not z['selected']['overlap']);
 with pg.expect_download() as d:pg.click('#json')
 cert=json.loads(Path(d.value.path()).read_text());ck('exported exact rows and xlsx provenance',cert==z);(QA/'example_certificate.json').write_text(json.dumps(cert,indent=2)+'\n');pg.close()
 for name,data in [('shared-string headers',change(shared,shared_other)),('inline-string headers',change(inline)),('stored ZIP',change(lambda t:None,compression=ZIP_STORED)),('trailing numeric zeros',change(lambda t:val(t,'B3','79.2000')))]:
  pg=new();ck(name+' accepted','3 rows checked' in load(pg,data));ck(name+' exact rows',accept(pg)['input_rows_exact']==rows);pg.close()
 pg=new();pg.fill('#q','79.75');pg.fill('#d','0.40');pg.fill('#e','0.25');ck('edited workbook preflight','3 rows checked' in load(pg,change(lambda t:val(t,'F3','76.60'))));z=accept(pg);ck('edited literal value',z['input_rows_exact'][1][5]==7660);ck('user settings retained',z['threshold_exact']==7975 and z['input_radius_exact']==40 and z['reference_radius_exact']==25);pg.close()
 pg=new();load(pg,got);accept(pg);before=pg.evaluate('report')
 for name,data,reason in cases:
  msg=load(pg,data);ck(name+' rejected',msg.startswith('Workbook not accepted:') and reason in msg);ck(name+' prior analysis preserved',pg.evaluate('report')==before and pg.locator('#excelApply').is_disabled());reject_results.append({'case':name,'message':msg})
 ck('wrong extension rejected','.xls and .xlsm' in load(pg,got,'template.xls'));ck('wrong extension preserves active',pg.evaluate('report')==before);pg.close()
 pg=new();ck('large workbook accepted','2000 rows checked' in load(pg,large(2000)));z=accept(pg);ck('2,000 exact rows retained',len(z['input_rows_exact'])==2000 and z['decision_index']==1999);ck('large workbook event',z['selected']['a']==[1999] and z['selected']['b']==['C']);pg.click('#tryHistory');z=pg.evaluate('report');ck('full witness 4,000 coordinates',len(z['common_observation_exact'])==4000);pg.close()
 pg=new();load(pg,got);pg.click('#excelClear');ck('clear pending disables apply',pg.locator('#excelApply').is_disabled() and pg.locator('#excelPreview').is_hidden());load(pg,got);pg.click('#reset');ck('reset clears staged workbook',pg.locator('#excelApply').is_disabled() and pg.locator('#excelPreview').is_hidden() and pg.evaluate('report.scenario')=='history');pg.close()
 pg=new(mobile=True);load(pg,got);ck('mobile no document overflow',pg.evaluate('document.documentElement.scrollWidth<=window.innerWidth+1'));pg.locator('#excelLab').scroll_into_view_if_needed();pg.screenshot(path=str(QA/'excel_preview_mobile.png'));ck('mobile accepted exact rows',accept(pg)['input_rows_exact']==rows);pg.close()
 ck('zero JavaScript errors',not errors);ck('zero network requests',not requests);b.close()
qa={'version':'3.2.0','html_sha256':hashlib.sha256((D/'index.html').read_bytes()).hexdigest(),'workbook_sha256':hashlib.sha256(original).hexdigest(),'checks_passed':len(checks),'checks':checks,'negative_fixtures':reject_results,'negative_count':len(cases)+1,'scope':'Local Chromium template-download/upload/validation; synthetic and protocol fixtures, not Microsoft Excel resave, physical validation, or independent human usability study. No external requests.','js_errors':errors,'requests':requests}
(QA/'QA_Excel.json').write_text(json.dumps(qa,indent=2)+'\n');print(json.dumps({k:v for k,v in qa.items() if k not in ('checks','negative_fixtures')},indent=2))
