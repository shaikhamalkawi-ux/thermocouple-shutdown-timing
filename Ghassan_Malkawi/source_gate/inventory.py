"""CSV structure inventory adapted from the research-stage source gate. No physical event admission. Standard library only."""
import csv, io

def inventory(b):
    if not b or b[:4096].lstrip().lower().startswith((b'<',b'{',b'[')) or b'\x00' in b: raise ValueError('Not a nonempty plain CSV')
    text=b.decode('utf-8-sig')
    first=text.splitlines()[0]
    delim=csv.Sniffer().sniff(first,delimiters=',;\t').delimiter
    r=csv.reader(io.StringIO(text),delimiter=delim,strict=True)
    head=next(r)
    if len(head)<2 or len(head)>1000 or not any(x.strip() for x in head): raise ValueError('Unusable header')
    count=0; ragged=0; blank=0
    for row in r:
        if not row or all(not x.strip() for x in row): blank+=1;continue
        count+=1;ragged+=len(row)!=len(head)
    return {'header':head,'columns':len(head),'delimiter':delim,'nonblank_data_records':count,'blank_records':blank,'ragged_records':ragged,'admission':'HOLD: header does not authenticate semantics or native timing'}

