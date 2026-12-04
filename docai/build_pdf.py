"""Create an interactive cover and preserve original pages. No automatic JS execution."""
import argparse,json,hashlib,tempfile
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor,white
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from pypdf import PdfReader,PdfWriter
from pypdf.generic import NameObject as N,DictionaryObject as D,ArrayObject as A,NumberObject as I,TextStringObject as S,DecodedStreamObject,BooleanObject
ROOT=Path(__file__).resolve().parent.parent
def build(source,ir,out):
    source=Path(source);out=Path(out);pack=json.loads(Path(ir).read_text(encoding="utf-8"))
    if pack["source_sha256"]!=hashlib.sha256(source.read_bytes()).hexdigest():raise ValueError("Source hash mismatch")
    reader=PdfReader(source)
    if len(reader.pages)!=pack["page_count"] or pack["output_page_offset"]!=1:raise ValueError("page mapping")
    # This is an unsigned derivative; do not claim source signatures survive.
    pdfmetrics.registerFont(TTFont("VN","/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"))
    pdfmetrics.registerFont(TTFont("VNB","/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"))
    with tempfile.TemporaryDirectory() as tmp:
        cover=Path(tmp)/"cover.pdf";c=canvas.Canvas(str(cover),pagesize=(595,842))
        dark=HexColor("#102B23");green=HexColor("#075C43")
        c.setFillColor(dark);c.rect(0,704,595,138,fill=1,stroke=0)
        def label(x,y,s,size=11,b=False,color=dark):
            c.setFont("VNB" if b else "VN",size);c.setFillColor(color);c.drawString(x,y,s)
        label(34,796,"BILA / DOCUMENT-NATIVE AI",11,True,white)
        label(34,755,"PDF tự truy xuất bằng chứng",23,True,white)
        label(34,730,"Research v0.5 · offline · mỗi lượt độc lập",11,False,white)
        label(34,678,"Câu hỏi / lệnh truy xuất",13,True)
        def field(name,x,y,w,h,v="",flags="",size=11):
            c.acroForm.textfield(name=name,x=x,y=y,width=w,height=h,value=v,fontName="Helvetica",fontSize=size,fieldFlags=flags,forceBorder=True,maxlen=16000)
        field("query",34,630,527,34,"sum cihp fij")
        label(34,608,"Chế độ: unicode hoặc cvnss",10)
        field("mode",34,570,220,30,"cvnss")
        label(34,500,"Kết quả và bằng chứng (trang nguồn / trang PDF)",11,True)
        field("answer",34,190,527,295,"READY", "multiline readOnly")
        field("status",34,152,527,24,"READY","readOnly",10)
        label(34,130,"Lệnh: lookup / sum / find / pages",10,True)
        label(34,112,"Ví dụ: sum cihp fij · lookup diar divq · pages",10)
        label(34,92,"Trang nguồn 1 tương ứng trang PDF 2. Kết quả OCR cần đối chiếu.",9)
        label(34,74,"Không hỗ trợ mọi câu hỏi tự do. Không tắt bảo mật trình đọc PDF.",9)
        label(34,55,"Unicode form phụ thuộc trình đọc; dùng Studio nếu không tương thích.",9)
        c.showPage();c.save()
        w=PdfWriter(clone_from=PdfReader(cover));w.append(reader,import_outline=False)
        pg=w.pages[0];form=w._root_object["/AcroForm"].get_object()
        code=(ROOT/"website/docai/core.js").read_text(encoding="utf-8").split("if(typeof module")[0]
        # Escape literal Unicode in JS and pack; PDF JS stream is ASCII.
        code=code.encode("ascii","backslashreplace").decode("ascii")
        js="(function(d){try{"+code+"\nvar p="+json.dumps(pack,ensure_ascii=True,separators=(",",":"))+";var e=DocAI(p),q=String(d.getField('query').value),m=String(d.getField('mode').value),o=e.ask(q,m);var ok=e.verify(q,m,o);d.getField('status').value=o.status+' | '+(ok?'verified':'not verified');d.getField('answer').value=(o.answer===null?'':o.answer+'\\n')+o.detail+'\\n'+o.evidence.map(function(x){return '[source '+x.page+' / PDF '+x.pdf_page+'] '+x.quote;}).join('\\n');}catch(x){d.getField('status').value='ERROR: '+x.message;}})(this);"
        stream=DecodedStreamObject();stream.set_data(js.encode("ascii"));action=D({N("/S"):N("/JavaScript"),N("/JS"):w._add_object(stream.flate_encode())})
        ap=DecodedStreamObject();ap.set_data(b"0.03 0.36 0.26 rg 0 0 277 30 re f 1 1 1 rg BT /F1 13 Tf 85 10 Td (ASK DOCUMENT) Tj ET")
        ap.update({N("/Type"):N("/XObject"),N("/Subtype"):N("/Form"),N("/BBox"):A([I(0),I(0),I(277),I(30)]),N("/Resources"):D({N("/Font"):D({N("/F1"):D({N("/Type"):N("/Font"),N("/Subtype"):N("/Type1"),N("/BaseFont"):N("/Helvetica-Bold")})})})})
        btn=D({N("/Type"):N("/Annot"),N("/Subtype"):N("/Widget"),N("/FT"):N("/Btn"),N("/Ff"):I(65536),N("/T"):S("ask"),N("/Rect"):A([I(284),I(570),I(561),I(600)]),N("/P"):pg.indirect_reference,N("/F"):I(4),N("/AP"):D({N("/N"):w._add_object(ap)}),N("/AA"):D({N("/U"):action})})
        ref=w._add_object(btn);pg["/Annots"].append(ref);form["/Fields"].append(ref);form[N("/NeedAppearances")]=BooleanObject(False)
        out.parent.mkdir(parents=True,exist_ok=True);w.write(out)
        result=PdfReader(out);assert len(result.pages)==len(reader.pages)+1
        for i,p in enumerate(reader.pages):assert result.pages[i+1].extract_text()==p.extract_text()
        assert "/OpenAction" not in result.trailer["/Root"]
        actual=result.get_fields()["ask"]["/AA"]["/U"]["/JS"].get_object().get_data();assert actual==js.encode("ascii")
        out.with_suffix(".embedded.js").write_bytes(actual);print("Document PDF",out.stat().st_size,"bytes")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("source");p.add_argument("ir");p.add_argument("output");a=p.parse_args();build(a.source,a.ir,a.output)
