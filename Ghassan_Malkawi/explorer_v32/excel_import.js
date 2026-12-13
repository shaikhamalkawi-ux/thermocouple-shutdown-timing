// Template-only XLSX intake. No spreadsheet engine, formula evaluation, or network access.
// ZIP support: bounded single-disk non-ZIP64 stored/deflated entries, checked CRC and sizes.
const XLSX_BASE64 = "__TEMPLATE__";
const XLSX_MIME = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet";
const X_NS = "http://schemas.openxmlformats.org/spreadsheetml/2006/main";
const R_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships";
const PKG_NS = "http://schemas.openxmlformats.org/package/2006/relationships";
const ZIP_LIMIT = 8_000_000, TOTAL_ZIP_LIMIT=20_000_000;
function xRequire(ok,msg){if(!ok)throw Error(msg);}
function xDecode(bytes){return new TextDecoder("utf-8",{fatal:true}).decode(bytes);}
function xCRC32(bytes){let crc=0xffffffff;for(const b of bytes){crc^=b;for(let i=0;i<8;i++)crc=(crc>>>1)^((crc&1)?0xedb88320:0);}return (crc^0xffffffff)>>>0;}
function xZip(bytes){
 const dv=new DataView(bytes.buffer,bytes.byteOffset,bytes.byteLength), n=bytes.length;
 const bounds=(p,l)=>xRequire(Number.isSafeInteger(p)&&Number.isSafeInteger(l)&&p>=0&&l>=0&&p+l<=n,"Invalid workbook ZIP bounds.");
 const u16=p=>{bounds(p,2);return dv.getUint16(p,true);},u32=p=>{bounds(p,4);return dv.getUint32(p,true);};
 let end=-1; for(let p=n-22;p>=Math.max(0,n-65557);p--){if(u32(p)===0x06054b50&&p+22+u16(p+20)===n){end=p;break;}}
 xRequire(end>=0,"Not a readable .xlsx ZIP archive. Use the supplied template or CSV.");
 const count=u16(end+10), sz=u32(end+12), start=u32(end+16);
 xRequire(u16(end+4)===0&&u16(end+6)===0&&u16(end+8)===count&&count>0&&count<=256&&start+sz===end,"Unsupported workbook ZIP directory (multi-disk, ZIP64 or too many parts).");
 let p=start,total=0; const entries=new Map();
 for(let i=0;i<count;i++){
  bounds(p,46);xRequire(u32(p)===0x02014b50,"Invalid workbook ZIP directory.");
  const flag=u16(p+8),method=u16(p+10),crc=u32(p+16),compressed=u32(p+20),size=u32(p+24),nl=u16(p+28),el=u16(p+30),cl=u16(p+32),disk=u16(p+34),local=u32(p+42);
  bounds(p+46,nl+el+cl);const name=xDecode(bytes.subarray(p+46,p+46+nl));p+=46+nl+el+cl;
  xRequire(p<=end&&disk===0&&!(flag&~0x080e)&&[0,8].includes(method)&&size<=ZIP_LIMIT&&compressed<=n,"Encrypted, oversized or unsupported workbook ZIP part.");
  xRequire(name&&!name.startsWith("/")&&!name.includes("\\")&&!name.split("/").includes("..")&&!entries.has(name),"Invalid or duplicate workbook part name.");
  xRequire(!/vbaProject|externalLinks\/|\.bin$/i.test(name),"Macros, embedded binary parts and external workbook links are not supported.");
  total+=size;xRequire(total<=TOTAL_ZIP_LIMIT,"Workbook expansion exceeds the supported limit.");
  bounds(local,30);xRequire(local<start&&u32(local)===0x04034b50&&u16(local+6)===flag&&u16(local+8)===method,"Invalid local ZIP header.");
  const lnl=u16(local+26),lel=u16(local+28),off=local+30+lnl+lel;
  bounds(local+30,lnl+lel);bounds(off,compressed);xRequire(off+compressed<=start&&xDecode(bytes.subarray(local+30,local+30+lnl))===name,"Workbook ZIP local entry mismatch.");
  if(!(flag&8))xRequire(u32(local+14)===crc&&u32(local+18)===compressed&&u32(local+22)===size,"Workbook ZIP local size or checksum mismatch.");
  entries.set(name,{off,compressed,size,method,crc});
 }
 xRequire(p===end,"Unexpected workbook ZIP directory length.");
 return {has:n=>entries.has(n),read:async name=>{
  const e=entries.get(name);xRequire(e,"Missing workbook part: "+name);
  const src=bytes.subarray(e.off,e.off+e.compressed);let out;
  if(e.method===0){out=src;}else{
   xRequire(typeof DecompressionStream!=="undefined","This browser cannot unzip Excel files; use CSV UTF-8.");
   let stream;try{stream=new Blob([src]).stream().pipeThrough(new DecompressionStream("deflate-raw"));}catch(err){throw Error("This browser does not support raw ZIP decompression; use CSV UTF-8.");}
   const reader=stream.getReader(), chunks=[];let got=0;
   try{for(;;){const {done,value}=await reader.read();if(done)break;got+=value.byteLength;if(got>e.size||got>ZIP_LIMIT){await reader.cancel();throw Error("Workbook ZIP expansion exceeds its declared size.");}chunks.push(value);}}
   finally{reader.releaseLock();}
   out=new Uint8Array(got);let k=0;for(const c of chunks){out.set(c,k);k+=c.length;}
  }
  xRequire(out.length===e.size&&xCRC32(out)===e.crc,"Workbook ZIP size or CRC mismatch.");return xDecode(out);
 }};
}
function xXML(text,root,ns){xRequire(!/<!\s*(DOCTYPE|ENTITY)\b/i.test(text),"DTD or entity declarations are not supported.");const doc=new DOMParser().parseFromString(text,"application/xml");xRequire(!doc.getElementsByTagName("parsererror").length&&doc.documentElement.localName===root&&doc.documentElement.namespaceURI===ns,"Invalid or unsupported workbook XML: "+root);return doc;}
const xAll=(e,n,ns=X_NS)=>Array.from(e.getElementsByTagNameNS(ns,n));
const xDirect=(e,n)=>Array.from(e.children).filter(c=>c.namespaceURI===X_NS&&c.localName===n);
function xNumber(text){
 // Remove only insignificant trailing zeros; never round or coerce spreadsheet values.
 let s=text.trim();xRequire(/^[+-]?\d+(?:\.\d+)?$/.test(s),"Use literal decimal numbers (no dates, formulas, exponents or text).");
 if(s.includes("."))s=s.replace(/0+$/,"").replace(/\.$/,"");return s;
}
async function readTemplateXlsx(file){
 xRequire(file.size>0&&file.size<=MAX_BYTES,"Workbook must be nonempty and at most 2 MB.");
 xRequire(/\.xlsx$/i.test(file.name),"Select the supplied .xlsx template; .xls and .xlsm are not supported.");
 const zip=xZip(new Uint8Array(await file.arrayBuffer()));
 const book=xXML(await zip.read("xl/workbook.xml"),"workbook",X_NS), rels=xXML(await zip.read("xl/_rels/workbook.xml.rels"),"Relationships",PKG_NS);
 const sheets=xAll(book,"sheet").filter(x=>x.getAttribute("name")==="Readings");xRequire(sheets.length===1,"Keep exactly one worksheet named Readings.");
 const relid=sheets[0].getAttributeNS(R_NS,"id");const rr=xAll(rels,"Relationship",PKG_NS).filter(x=>x.getAttribute("Id")===relid);
 xRequire(rr.length===1&&rr[0].getAttribute("Type")===R_NS+"/worksheet"&&rr[0].getAttribute("TargetMode")!=="External","Readings worksheet relationship is invalid.");
 let target=rr[0].getAttribute("Target");target=target.startsWith("/")?target.slice(1):"xl/"+target;
 xRequire(/^xl\/worksheets\/[A-Za-z0-9_.-]+\.xml$/.test(target),"Unsupported Readings worksheet path.");
 const sheet=xXML(await zip.read(target),"worksheet",X_NS);
 xRequire(!xAll(sheet,"mergeCell").length,"Do not merge cells in the Readings worksheet.");
 let strings=[];if(zip.has("xl/sharedStrings.xml")){const ss=xXML(await zip.read("xl/sharedStrings.xml"),"sst",X_NS);strings=xAll(ss,"si").map(s=>xAll(s,"t").map(t=>t.textContent).join(""));}
 // Admit only general or plain number formats; reject date/time, percentage, currency etc.
 let formats=new Map(),xf=[];if(zip.has("xl/styles.xml")){const st=xXML(await zip.read("xl/styles.xml"),"styleSheet",X_NS);for(const n of xAll(st,"numFmt")){formats.set(n.getAttribute("numFmtId"),n.getAttribute("formatCode"));}const group=xAll(st,"cellXfs");xRequire(group.length===1,"Unsupported workbook cell styles.");xf=xDirect(group[0],"xf");}
 function xPlainStyle(cell){const style=cell.getAttribute("s")||"0";xRequire(/^\d+$/.test(style),"Invalid workbook cell style.");if(!xf.length){xRequire(style==="0","Missing workbook numeric style.");return;}const entry=xf[Number(style)];xRequire(entry,"Invalid workbook cell style.");const id=entry.getAttribute("numFmtId")||"0";const code=formats.get(id);const ok=code===undefined?["0","1","2","3","4"].includes(id):/^(?:General|[0#]+(?:,[0#]+)*(?:\.[0#]+)?)$/i.test(code);xRequire(ok,"Use General or plain Number formatting; date, time, percentage and other special formats are not supported.");}
 const sd=xAll(sheet,"sheetData");xRequire(sd.length===1,"Readings worksheet has no unique data table.");
 let table=new Map();let seen=new Set();
 for(const row of xDirect(sd[0],"row")){
  const rn=row.getAttribute("r");xRequire(/^\d+$/.test(rn),"Invalid worksheet row index.");
  const ri=Number(rn);xRequire(Number.isSafeInteger(ri)&&ri>=1&&ri<=1048576&&!seen.has(ri),"Duplicate or invalid worksheet row index.");seen.add(ri);
  const cells=new Map();let any=false;
  for(const c of xDirect(row,"c")){
   const ref=c.getAttribute("r"),m=/^([A-Z]+)([1-9]\d*)$/.exec(ref);xRequire(m&&Number(m[2])===ri&&!cells.has(m[1]),"Invalid or duplicate worksheet cell.");
   const v=xDirect(c,"v"),is=xDirect(c,"is"),f=xDirect(c,"f"),t=c.getAttribute("t")||"n";
   xRequire(!f.length,"Formulas are not supported in Readings; use verified literal measured values.");
   xRequire(v.length<=1&&is.length<=1,"Invalid worksheet cell content.");let raw=v.length?v[0].textContent:"";
   if(t==="s"&&raw!==""){xRequire(/^\d+$/.test(raw)&&Number(raw)<strings.length,"Invalid shared string index.");raw=strings[Number(raw)];}
   else if(t==="inlineStr"){raw=is.length?xAll(is[0],"t").map(t=>t.textContent).join(""):"";}
   if(raw!==""){any=true;xRequire(/^[A-G]$/.test(m[1]),"Readings must contain only the seven template columns A:G.");if(ri>1){xRequire(t==="n","Readings must contain literal numeric cells, not dates, text or errors.");xPlainStyle(c);raw=xNumber(raw);}}
   cells.set(m[1],raw);
  }
  if(any){xRequire(ri<=MAX_ROWS+1,"Readings exceeds the 2,000-row limit. No truncation was performed.");table.set(ri,Array.from("ABCDEFG",k=>cells.get(k)||""));}
 }
 const keys=HEADER.split(","),head=table.get(1);xRequire(head&&head.every((x,i)=>x===keys[i]),"Keep the original seven headers in Readings row 1.");
 const last=Math.max(...table.keys());xRequire(last>=3&&last<=MAX_ROWS+1,"Supply 2–2,000 complete data rows.");const data=[];
 for(let i=2;i<=last;i++){const r=table.get(i);xRequire(r&&r.every(x=>x!==""),"Missing value or row in Readings at row "+i+". No gap filling was performed.");data.push(r);}
 return mapRows({headers:keys,data},[0,1,2,3,4,5,6]);
}
let excelGeneration=0, pendingExcel=null;
function clearExcel(message="No workbook loaded. Download the template to start."){
 excelGeneration++;pendingExcel=null;$("excelFile").value="";$("excelConfirm").checked=false;$("excelConfirm").disabled=true;$("excelApply").disabled=true;$("excelPreview").hidden=true;put("excelStatus",message);
}
$("downloadXlsx").addEventListener("click",()=>{const a=Uint8Array.from(atob(XLSX_BASE64),s=>s.charCodeAt(0));saveFile("DGIG_Excel_Input_Template.xlsx",a,XLSX_MIME);});
$("excelFile").addEventListener("change",async()=>{
 const generation=++excelGeneration;pendingExcel=null;$("excelConfirm").checked=false;$("excelConfirm").disabled=true;$("excelApply").disabled=true;$("excelPreview").hidden=true;const file=$("excelFile").files[0];if(!file){put("excelStatus","No workbook selected.");return;}put("excelStatus","Checking Readings sheet locally…");
 try{const r=await readTemplateXlsx(file);if(generation!==excelGeneration)return;pendingExcel=r;$("excelConfirm").disabled=false;$("excelPreviewHead").replaceChildren();const tr=document.createElement("tr");for(const h of HEADER.split(",")){const th=document.createElement("th");th.textContent=h;tr.append(th);}$("excelPreviewHead").append(tr);$("excelPreviewRows").replaceChildren();for(const a of r.slice(0,3)){const tr=document.createElement("tr");for(const v of a){const td=document.createElement("td");td.textContent=fmt(v);tr.append(td);}$("excelPreviewRows").append(tr);}$("excelPreview").hidden=false;put("excelStatus",r.length+" rows checked. Preview shows up to 3 rows. Confirm units and alignment, then Apply Excel readings. Previous analysis is still active.");}
 catch(err){if(generation===excelGeneration)put("excelStatus","Workbook not accepted: "+err.message+" Previous accepted analysis remains active. Correct the file or use CSV UTF-8.");}
});
$("excelConfirm").addEventListener("change",()=>{$("excelApply").disabled=!pendingExcel||!$("excelConfirm").checked;});
$("excelApply").addEventListener("click",()=>{
 if(!pendingExcel||!$("excelConfirm").checked)return;const r=pendingExcel;custom=r;customTimeUnit="min";customProvenance={type:"xlsx_template",sheet:"Readings",selected_headers:HEADER.split(","),time_unit:"min",temperature_unit:"C",source_row_count:r.length,user_confirmed_alignment:true};$("scenario").value="custom";loadScenario();clearExcel(r.length+" Excel rows accepted. Review the active User-supplied pair, threshold, uncertainty bounds and decision sample. No values were rounded or filled.");$("conditions").scrollIntoView({block:"start"});
});
$("excelClear").addEventListener("click",()=>clearExcel());
$("reset").addEventListener("click",()=>clearExcel());
