from pypdf import PdfReader
from pathlib import Path
r=PdfReader("docai/v06/export-test.pdf")
assert len(r.pages)==4
assert "/OpenAction" not in r.trailer["/Root"]
f=r.get_fields()
assert set(f)=={"query","mode","answer","status","ask"}
js=f["ask"]["/AA"]["/U"]["/JS"]
assert "DocAI(" in str(js)
for p in r.pages[1:]:assert "/Annots" not in p or not p["/Annots"]
Path("docai/v06/export-test.js").write_text(str(js),encoding="utf-8")
print("Exported PDF structure PASS")
