"""Compile a source PDF to lossless extracted-text IR, with optional PP-StructureV3 JSON.
Source bytes remain separate; NFC is used only by the runtime index. No OCR guessed."""
import argparse,hashlib,json,re
from pathlib import Path
from pypdf import PdfReader
def compile_pdf(pdf,ocr_dir=None):
    pdf=Path(pdf);raw=pdf.read_bytes();reader=PdfReader(pdf)
    if reader.is_encrypted:raise ValueError("Encrypted PDF: decrypt with authorization before compiling")
    if len(reader.pages)>2000:raise ValueError("Page limit")
    parsed={}
    if ocr_dir:
        for path in sorted(Path(ocr_dir).glob("*.json")):
            x=json.loads(path.read_text(encoding="utf-8"));x=x.get("res",x)
            idx=x.get("page_index")
            if type(idx) is not int or not 0<=idx<len(reader.pages) or idx in parsed:raise ValueError("Missing, duplicate or invalid Paddle page_index")
            if not isinstance(x.get("parsing_res_list"),list):raise ValueError("Paddle block list")
            parsed[idx]=x["parsing_res_list"]
    blocks=[];missing=[];pages=[]
    for i,p in enumerate(reader.pages):
        text=p.extract_text() or "";pages.append({"page":i+1,"extracted_text":text})
        rows=[]
        if i in parsed:
            for x in parsed[i]:
                v=x.get("block_content")
                if not isinstance(v,str) or not v.strip():continue
                # HTML tables remain uninterpreted text: no cell-level claims.
                rows.append((v,"paddle-structure",x.get("block_bbox"),x.get("block_label","unknown")))
        else:
            rows=[(line,"embedded-text",None,"line") for line in text.splitlines() if line.strip()]
        if not rows or (i not in parsed and ("\ufffd" in text or len(text.strip())<12)):missing.append(i+1)
        for j,(v,src,bbox,label) in enumerate(rows):
            if len(v)>16000:raise ValueError("Oversize block; segment before packing")
            blocks.append({"id":f"p{i+1}b{j+1}","page":i+1,"text":v,"source":src,"bbox":bbox,"coordinate_space":"paddle-output-pixels" if bbox is not None else None,"label":label})
    if len(blocks)>20000:raise ValueError("Block limit")
    return {"schema":"bila-docir/1","title":pdf.name,"source_sha256":hashlib.sha256(raw).hexdigest(),"page_count":len(reader.pages),"output_page_offset":1,"unresolved_pages":missing,"pages":pages,"blocks":blocks}
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("pdf");p.add_argument("output");p.add_argument("--paddle-json");a=p.parse_args()
    d=compile_pdf(a.pdf,a.paddle_json);Path(a.output).write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding="utf-8")
    print("IR pages",d["page_count"],"blocks",len(d["blocks"]),"unresolved",d["unresolved_pages"])
