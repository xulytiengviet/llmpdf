# Verified initial research build — 2026-12-04

Commit 16546391831ba9cef50c32a8c8d871c4b6b9b450; [Actions run 47258273036](https://github.com/xulytiengviet/llmpdf/actions/runs/47258273036), conclusion success. Artifact ID 15804298055; ZIP SHA-256 a612ea66e877c043fab94a5b3dc1c6da0e9d123d865d39aff19f296ff04b244c.
- 396 symbolic checks; 8 original synthetic sentences; 100 FP32 and 60 QAT training steps; seed 42.
- Training loss 0.05363724008202553 (not a held-out test).
- Model JSON 376271 bytes; PDF 387410 bytes.
- Max absolute logit error vs PyTorch 0.000003814697265625; top-1 matches 12/12 prompt positions.
- Input: AI là gì?; generated continuation (24 IDs): " AI là trí tuệ nhân".
- Actual JavaScript neural generation verified in Node. PDF structure built; browser viewer execution and Unicode form rendering not verified.
- No original Student checkpoint or proprietary converter was available. Synthetic corpus uses literal IDs, not true CVNSS conversion.
- No general linguistic quality or performance claim.
