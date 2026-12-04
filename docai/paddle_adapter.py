"""Optional PP-StructureV3 local adapter. Requires separately installed PaddleOCR + PaddlePaddle.
The compiler accepts its documented JSON output; do not use unverified OCR as ground truth."""
import argparse
from pathlib import Path
from paddleocr import PPStructureV3
p=argparse.ArgumentParser();p.add_argument("pdf");p.add_argument("out");p.add_argument("--lang",default="vi");a=p.parse_args()
out=Path(a.out);out.mkdir(parents=True,exist_ok=True)
if any(out.iterdir()):raise SystemExit("Use an empty output directory to prevent mixed documents")
pipeline=PPStructureV3(lang=a.lang,use_doc_orientation_classify=False,use_doc_unwarping=False)
for i,res in enumerate(pipeline.predict(a.pdf)):
    res.save_to_json(save_path=str(out/f"page-{i+1:05}.json"))
print("Inspect OCR output and source pages before certifying data.")
