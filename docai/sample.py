import json
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
from compiler import compile_pdf
from build_pdf import build
root=Path(__file__).resolve().parent.parent
fixture=json.loads((root/"website/docai/demo.json").read_text(encoding="utf-8"))
out=root/"website/builds";out.mkdir(exist_ok=True);source=out/"BILA-DocAI-Source.pdf"
pdfmetrics.registerFont(TTFont("VN","/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"))
c=canvas.Canvas(str(source),pagesize=(595,842))
for p in range(1,fixture["page_count"]+1):
    c.setFillColor(HexColor("#102B23"));c.setFont("VN",13)
    for j,b in enumerate(x for x in fixture["blocks"] if x["page"]==p):c.drawString(42,780-j*32,b["text"])
    c.showPage()
c.save()
pack=compile_pdf(source)
assert not pack["unresolved_pages"]
expected={b["id"]:b for b in fixture["blocks"]}
assert len(pack["blocks"])==len(expected)
for b in pack["blocks"]:
    old=expected[b["id"]];assert b["text"]==old["text"],(b,old)
    if "cvnss" in old:b["cvnss"]=old["cvnss"]
pack["title"]=fixture["title"]
ir=out/"BILA-DocAI-IR.json";ir.write_text(json.dumps(pack,ensure_ascii=False,indent=2),encoding="utf-8")
build(source,ir,out/"BILA-DocAI.pdf")
