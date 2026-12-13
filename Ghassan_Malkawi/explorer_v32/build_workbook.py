from pathlib import Path
from artifact_tool import Workbook, SpreadsheetFile
import zipfile, xml.etree.ElementTree as ET, csv
D=Path(__file__).resolve().parent
wb=Workbook.create()
sh=wb.worksheets.add('Readings'); guide=wb.worksheets.add('Start Here')
head=['minute','reference_A_C','reference_B_C','base_A_C','base_B_C','extra_A_C','extra_B_C']
rows=[[0,77,77.1,75,75.2,75,75.1],[10,79.2,78.8,77,77.3,76,77],[20,81,79.2,78.4,78.6,78.1,78.3]]
sh.get_range('A1:G4').values=[head]+rows
sh.get_range('A1:G1').format={'fill':'#173B52','font':{'bold':True,'color':'#FFFFFF','size':10},'horizontal_alignment':'center','vertical_alignment':'center','row_height':30}
sh.get_range('A:G').format.column_width=19
sh.get_range('A2:G4').format={'fill':'#E6F4F2','font':{'color':'#15569C'},'row_height':23,'horizontal_alignment':'right'}
sh.get_range('A2:G4').set_number_format('0.00')
sh.freeze_panes.freeze_rows(1)
# A single editable input sheet, deliberately no equations or helper cells on it.
guide.merge_cells('A1:D1');guide.get_range('A1').values=[['DGIG | Excel input template']]
guide.get_range('A1:D1').format={'fill':'#173B52','font':{'bold':True,'size':18,'color':'#FFFFFF'},'row_height':36,'vertical_alignment':'center'}
guide.merge_cells('A2:D2');guide.get_range('A2').values=[['SYNTHETIC TRAINING DATA  •  Not measured plant evidence']]
guide.get_range('A2:D2').format={'fill':'#D9EEEA','font':{'bold':True,'color':'#145D57'},'row_height':25}
guide.get_range('A:A').format.column_width=19;guide.get_range('B:D').format.column_width=25
items=[('1. Try the example','Open Readings. The 3 rows are a complete example from Section 2.1. A and B are two different histories, not two sensors.'),('2. Enter your data','Replace all three example rows with your own two aligned histories. Keep the header and sheet name. Add 2–2,000 contiguous rows; no gaps or formulas.'),('3. Save and import','Save as .xlsx. In DGIG Explorer choose Upload Excel template; confirm the time and temperature units, then apply. The workbook stays in your browser.'),('4. Check settings','For the example use threshold 80 °C, input error bound 0.35 K, reference error bound 0.35 K and horizon 20 min. Set these in the app; the workbook does not set them automatically.'),('5. Compare and export','Compare Base history, Base + latest extra and Base + full extra history. Read the outcome; save the engineering report and certificate JSON.'),('Fallback','If direct Excel import is not supported in your browser, select Readings in Excel and save a copy as CSV UTF-8, then use CSV mapping. Do not resample or round to force acceptance.'),('Eligibility','Time is elapsed minutes (not dates or Excel time serials); temperatures are °C. Enter literal numeric values, up to two decimal places. Use actual justified absolute error bounds, not RMSE.')]
for i,(a,b) in enumerate(items,4):
 guide.get_range(f'A{i}').values=[[a]];guide.merge_cells(f'B{i}:D{i}');guide.get_range(f'B{i}').values=[[b]];guide.get_range(f'A{i}:D{i}').format={'fill':'#F1F6F8' if i%2==0 else '#FFFFFF','row_height':44,'vertical_alignment':'center','wrap_text':True};guide.get_range(f'A{i}').format.font.bold=True
for r,label in [(12,'Column dictionary'),(21,'Expected example results (fixed teaching values)')]:
 guide.merge_cells(f'A{r}:D{r}');guide.get_range(f'A{r}').values=[[label]];guide.get_range(f'A{r}:D{r}').format={'fill':'#173B52','font':{'bold':True,'color':'#FFFFFF'},'row_height':25}
desc=['Elapsed native time, minutes; both histories share this grid.','Reference in history A; defines the upward crossing.','Reference in history B; defines the upward crossing.','Base sensor, history A.','Base sensor, history B.','Additional sensor, history A.','Additional sensor, history B.']
for i,(a,b) in enumerate(zip(head,desc),13):
 guide.get_range(f'A{i}').values=[[a]];guide.merge_cells(f'B{i}:D{i}');guide.get_range(f'B{i}').values=[[b]];guide.get_range(f'A{i}:D{i}').format={'row_height':25,'wrap_text':True,'fill':'#F1F6F8' if i%2==0 else '#FFFFFF','vertical_alignment':'center'}
guide.get_range('A22:D25').values=[['Sensor menu','Largest gap (K)','Critical radius (K)','Outcome'],['Base',.3,.15,'Conflict'],['Base + latest extra',.3,.15,'Conflict'],['Base + full extra',1,.5,'Pair separated']]
guide.get_range('A22:D22').format={'fill':'#D9EEEA','font':{'bold':True,'color':'#173B52'},'row_height':27,'wrap_text':True}
guide.get_range('A23:D25').format={'row_height':30,'wrap_text':True,'vertical_alignment':'center'}
guide.get_range('B23:C25').set_number_format('0.00')
guide.merge_cells('A27:D27');guide.get_range('A27').values=[['Scope: Only this pair and the assumed bounds are evaluated. No general sensor removal, plant-control or safety guarantee.']];guide.get_range('A27:D27').format={'wrap_text':True,'row_height':40,'fill':'#FDEEDB','font':{'color':'#854D0E'}}
guide.merge_cells('A29:D29');guide.get_range('A29').values=[['Application: https://shaikhamalkawi-ux.github.io/thermocouple-shutdown-timing/']];guide.get_range('A29:D29').format={'wrap_text':True,'row_height':30,'font':{'color':'#15569C'}}
print(wb.inspect({'kind':'table','range':'Readings!A1:G4','include':'values,formulas','table_max_rows':4,'table_max_cols':7}).ndjson)
print(wb.inspect({'kind':'match','search_term':'#REF!|#DIV/0!|#VALUE!|#NAME\\?|#N/A','options':{'use_regex':True,'max_results':30},'summary':'formula errors'}).ndjson)
wb.render({'sheet_name':'Readings','range':'A1:G5','scale':1.6}).save(str(D/'QA/workbook_readings.png'))
wb.render({'sheet_name':'Start Here','range':'A1:D29','scale':1.2}).save(str(D/'QA/workbook_guide.png'))
path=D/'DGIG_Excel_Input_Template.xlsx';SpreadsheetFile.export_xlsx(wb).save(str(path))
with zipfile.ZipFile(path) as z:
 assert z.testzip() is None
 print(z.namelist());print(z.read('xl/workbook.xml').decode()[:1400]);print(z.read('xl/worksheets/sheet1.xml').decode()[:3000])
print(path, path.stat().st_size)
