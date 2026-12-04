# BILA LLM.PDF — Native research preview 0.1
Independent implementation, additive to the upstream fork. PDF is the container, CVNSS4.0 the linguistic representation, Base27 the symbol layer, balanced trits the weight representation, Student-396K the neural architecture, CRT108 an experimental representation (not injected into pretrained embeddings).

## Run
Node 22, Python 3.12, CPU PyTorch 2.10, NumPy 2.2.6.
```sh
node native-pdf/test.cjs
python native-pdf/train.py --out out/model.json
node native-pdf/test.cjs out/model.json out/model.reference.json
node native-pdf/build.cjs out/model.json out/BILA-Nano.pdf
```
Open the PDF in a compatible desktop viewer and explicitly press RUN MODEL. The default prompt is ASCII; for the synthetic model try literal mode with "AI là gì?". Viewer execution/Unicode rendering must be tested on Chrome/Edge; no security setting changes recommended. Output also includes token IDs. The synthetic model is actually optimized on eight original tiny sentences; it is NOT the existing Student checkpoint and is NOT a general Vietnamese chatbot. No quality claim.

## Reuse authorized Student checkpoint (local only)
```sh
python native-pdf/train.py --artifacts /path/to/student/artifacts --allow-authorized-local --out out/student.json
node native-pdf/test.cjs out/student.json out/student.reference.json
node native-pdf/build.cjs out/student.json out/Student.pdf
```
The input directory needs student-trit.npz and trit-manifest.json from the Student project. Do not distribute resulting PDF or model unless authorized. No converter embedded. Modes: literal = UTF-8 bytes; cvnss = already verified core codes (not a converter); ids = mixed ID array from authorized preprocessing. The separate CVNSS4.0 audit-safe oracle and collision-aware span metadata must stay local unless authorized. Core mapping follows Student/base27.py. The ring functions are exact CRT transport, not a learned ring model.

## Architecture
V=286, D=96, 4 blocks, 4 heads, FF=256, learned positions up to 256, tied embeddings, RMSNorm, GELU, causal attention. FP32 KV cache; ternary linear dot kernel with packed trit5 on disk, decoded Int8 in memory. Greedy generation; max 32 output tokens per click; no requests, auto-run, eval, or external API. Model JSON includes status and tensor shapes. No cryptographic signature. No general PDF parsing or RAG. Reference logits compared at every prompt position, not a linguistic benchmark.

## License
New files in native-pdf are independently authored MIT (see LICENSE). Existing upstream files untouched; upstream license not established. Student architecture and checkpoint format reference: https://github.com/xulytiengviet/Student (MIT code; data/checkpoints separate). Proprietary converter not included. No right to distribute upstream binaries implied.

## CVNSS4.0 exact local bridge
The pin and audit match CVNSS4.0-CIR and the conservative Student preprocessing policy. Requires the separately authorized 5.0.0-audit-safe file; no converter is bundled. In the PDF select ids and paste the IDs array from the encoder; copy generated IDs back for canonical decoding. Generated invalid UTF-8 is rejected by the oracle decoder. The bridge preserves source spans and abstains from converting non-round-tripping words. It does not claim arbitrary generated CVNSS is uniquely reversible.
```sh
node native-pdf/oracle.cjs /path/to/licensed.js encode "Tôi yêu tiếng Việt"
node native-pdf/oracle.cjs /path/to/licensed.js decode '[283,26,284]'
python native-pdf/train.py --prepared /path/to/Student/data/prepared --allow-authorized-local --out out/cvnss-model.json
```
Training uses Student's prepared train.json ID sequences, not the private source corpus. Rights confirmation required. Train loss is not a held-out benchmark. Prepared model and proprietary files must remain local unless separately cleared. The PDF prints generated IDs; offline canonical decoding via the authorized local bridge is not built into the PDF.

## Verification and attribution
[Initial verified build](REPORT.md) · [Student MIT notice](THIRD_PARTY_NOTICES.md). The CI test also executes the embedded PDF button code against mocked AcroForm fields; this is not a substitute for real viewer execution.

## Studio v0.2
https://xulytiengviet.github.io/llmpdf/ — browser Worker inference, hash-pinned local oracle, Base27 and CRT108, CI-built downloadable literal and mixed CVNSS PDFs, machine-readable evidence. The public mixed fixture contains eight original synthetic sentences represented as IDs from the authorized converter. No converter bundled. Browser tests run before Pages deploy; actual PDF viewer support remains unverified. See website/oracle-audit.json.

### Pages synchronization
The canonical source is `main:website/`, with `native-pdf/core.cjs` copied at build time. Set Settings → Pages → Build and deployment → Source to **GitHub Actions** (not branch root), to prevent Jekyll branch builds from overwriting the verified Studio release. The deploy workflow tests the two profiles at exact reference token IDs, downloads and hashes the two PDF files, rejects an invalid local converter, verifies mobile layout, and publishes the same tested directory. No private converter included. `bila-studio-v0.2` is the independently downloadable CI artifact.

### Root entrypoint fix
`index.html` is a generated mirror of `website/index.html` with corrected asset paths, and `.nojekyll` prevents README from becoming the home page. Run `node native-pdf/sync-root.cjs` after editing HTML or runtime; CI checks for drift and smoke-tests both root and website layouts. Models and PDFs are generated by Actions, so branch-root-only hosting is a UI fallback, not a complete release. Use Settings → Pages → Source: GitHub Actions to serve the verified package. [Verified Studio v0.2 artifact (2026-12-04)](https://github.com/xulytiengviet/llmpdf/actions/runs/47282923514/artifacts/15816615505).

## Fast Chat 45K
[Source, benchmarks and reversible transport](fast/README.md).
