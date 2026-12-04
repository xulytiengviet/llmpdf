# BILA DocAI v0.5 — evidence-first research core

**Not a leaderboard claim.** Implements document-specific, stateless extractive QA and integer calculation. No LLM generation in this core; Micro-264 remains separate. Source pages, source SHA-256, physical page and output offset, exact block evidence, optional CVNSS parallel representation. Generic BM25 results are candidates, not verified answers. Only explicit field commands are supported. Sum covers all exact field occurrences and rejects unresolved pages, incompatible units and overflow. Input text is data, never an instruction. The verifier checks consistency with the compiled IR, not the truth of the source or OCR.

## Run (Python 3.12, Node 22)
```sh
pip install pypdf==5.9.0 reportlab==4.4.9
python docai/compiler.py input.pdf ir.json
node docai/encode-ir.cjs ir.json /local/authorized-converter.js encoded.json
python docai/build_pdf.py input.pdf encoded.json output.pdf
```
For Unicode-only IR use ir.json and change the cover mode to unicode. For sample: `python docai/sample.py`; `node docai/test.cjs`; `node docai/pdf-test.cjs`. Font path uses DejaVu on Linux. Source signatures are not preserved; do not use derivative as signed original. No proprietary converter bundled. Optional local PaddleOCR import: install compatible PaddlePaddle and PaddleOCR with document parsing dependencies separately, confirm model/data licenses; `python docai/paddle_adapter.py input.pdf ocr`; `python docai/compiler.py input.pdf ir.json --paddle-json ocr`. The adapter is based on documented PP-StructureV3 page_index/parsing_res_list/block_bbox/block_content; OCR model execution not tested in standard CI. OCR coordinates preserved in Paddle output pixel space, not mapped to PDF points. No cell-level table claims. Upstream PaddleOCR Apache-2.0 code not copied: https://github.com/PaddlePaddle/PaddleOCR ; https://www.paddleocr.ai/v3.1.0/en/version3.x/pipeline_usage/PP-StructureV3.html

## Benchmarks
12 synthetic documents, 72 structured queries, no fitting; compare same command suite with top-1 BM25, report answer exact (including correct abstention), page F1, abstention. This is a deterministic regression suite written alongside implementation; not independent held-out benchmark. External LAVA, VMMU, VN-MTEB scores remain unmeasured; official ranking requires official evaluator, allowed compute and held-out labels. Next: separate document-family splits, real Vietnamese PDFs, OCR CER, multi-page graph, trained query router/reranker, table extraction, multimodal evidence. Do not tune on blind test. No claim of first place.
