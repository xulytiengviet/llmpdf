"""Local-only feature export from an independently licensed GoiBERT checkpoint.
Input JSONL lines: {"q":"CVNSS prompt","vi":"aligned Vietnamese original"}.
The caller must verify alignment using their licensed CVNSS converter.
Never publishes weights, features, or text."""
import argparse,json,hashlib
from pathlib import Path
import torch
from transformers import AutoTokenizer,AutoModel
from torch.nn import functional as F
p=argparse.ArgumentParser();p.add_argument("--model",type=Path,required=True);p.add_argument("--pairs",type=Path,required=True);p.add_argument("--out",type=Path,required=True);p.add_argument("--confirm-license-and-alignment",action="store_true");a=p.parse_args()
if not a.confirm_license_and_alignment:raise SystemExit("Confirm local model license, data rights and verified prompt alignment")
if not a.model.is_dir():raise SystemExit("Local model directory required; no automatic download")
rows=[json.loads(l) for l in a.pairs.read_text(encoding="utf-8").splitlines() if l.strip()]
if not rows or len({r["q"] for r in rows})!=len(rows) or any(not isinstance(r["vi"],str) or not r["vi"].strip() for r in rows):raise ValueError("pairs")
tok=AutoTokenizer.from_pretrained(str(a.model),local_files_only=True,trust_remote_code=False)
m=AutoModel.from_pretrained(str(a.model),local_files_only=True,trust_remote_code=False).eval()
features={}
with torch.inference_mode():
    for r in rows:
        x=tok(r["vi"],return_tensors="pt",truncation=True,max_length=256)
        h=m(**x).last_hidden_state
        mask=x["attention_mask"].unsqueeze(-1).to(h.dtype)
        v=F.normalize((h*mask).sum(1)/mask.sum(1).clamp_min(1),dim=-1)[0]
        features[r["q"]]=v.float().tolist()
a.out.parent.mkdir(parents=True,exist_ok=True)
a.out.write_text(json.dumps({"schema":"bila-sentence-teacher/1","pair_sha256":hashlib.sha256(a.pairs.read_bytes()).hexdigest(),"pooling":"masked-mean-L2","features":features},ensure_ascii=False),encoding="utf-8")
print("Local features:",len(features),"dimension:",len(next(iter(features.values()))))
