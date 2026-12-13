from pathlib import Path
import base64, hashlib
D=Path(__file__).resolve().parent
base=(D/'V31_baseline.html').read_text(); assert hashlib.sha256((D/'V31_baseline.html').read_bytes()).hexdigest()=='bc0721e7584b33d9a38cb19d112f5aaf8e97e40be1d73ffa38e7e36f131ab523'
s=base.replace('const VERSION="3.1.0"','const VERSION="3.2.0"').replace('DGIG Explorer v3.1.0','DGIG Explorer v3.2.0')
s=s.replace('Choose an example or map columns from an aligned CSV.','Choose an example, Excel template or aligned CSV.')
s=s.replace('<a href="#engineeringSummary">Go to engineering review</a><button', '<a href="#engineeringSummary">Go to engineering review</a><a href="#excelLab">Use Excel template</a><button',1)
s=s.replace('<section class="panel step-link" id="inputPanel">',(D/'excel_panel.html').read_text()+'\n<section class="panel step-link" id="inputPanel">',1)
s=s.replace('</style>', '.split>*,.controls>*,.inputs>*,.mapgrid>*{min-width:0}.tablewrap,.plotwrap{max-width:100%;min-width:0}input[type=file]{max-width:100%}\n</style>',1)
s=s.replace('</script>\n</body>',(D/'excel_import.js').read_text().replace('__TEMPLATE__',base64.b64encode((D/'DGIG_Excel_Input_Template.xlsx').read_bytes()).decode())+'\n</script>\n</body>',1)
assert 'id="excelLab"' in s and '__TEMPLATE__' not in s
# Original scientific function bodies byte-identical.
for fun in ['firstSet','opposingMargin','analyze','mapRows']:
 def get(x):
  start=x.index('function '+fun+'(');end=x.index('\n}',start)+2 if fun=='mapRows' else x.index('\n',start);return x[start:end]
 assert get(s)==get(base),fun
(D/'index.html').write_text(s)
print('HTML SHA256',hashlib.sha256((D/'index.html').read_bytes()).hexdigest(), 'size',len(s.encode()))
