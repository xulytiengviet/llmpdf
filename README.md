<img src="./assets/logo.svg" width="300px">

[![BILA Studio CI/CD](https://github.com/xulytiengviet/llmpdf/actions/workflows/deploy-pages.yml/badge.svg?branch=main)](https://github.com/xulytiengviet/llmpdf/actions/workflows/deploy-pages.yml)

> [BILA LLM.PDF Studio v0.2](https://xulytiengviet.github.io/llmpdf/) — Vietnamese native research extension: [BILA LLM.PDF / Student-396K](native-pdf/README.md). Independent JavaScript Trit runtime, offline PDF builder, CVNSS4.0 local bridge and reproducible tests. Upstream content below is preserved.

> Run LLMs inside a PDF file.

Watch how llm.pdf was built [on YouTube](https://youtu.be/4cBom2lAx-g).

## What is llm.pdf?

This is a proof-of-concept project, showing that it's possible to run an entire Large Language Model in nothing but a PDF file.

It uses [Emscripten](https://emscripten.org/) to compile [llama.cpp](https://github.com/ggml-org/llama.cpp?tab=readme-ov-file) into [asm.js](https://en.wikipedia.org/wiki/Asm.js), which can then be run in the PDF using an old PDF JS injection.

Combined with embedding the entire LLM file into the PDF with base64, we are able to run LLM inference in nothing but a PDF.

[Watch the video on YouTube](https://youtu.be/4cBom2lAx-g) to learn the full story!

## Load a Custom Model in the PDF

The `scripts/generatePDF.py` file will help you create a PDF with any compatible LLM.

The easiest way to get started is with the following command:
```sh
cd scripts
python3 generatePDF.py --model "path/for/model.gguf" --output "path/to/output.pdf"
```

### Choosing a Model

Here's the general guidelines when picking a model:

* Only GGUF quantized models work.
* Generally, try to use Q8 quantized models, as those run the fastest.
* For reference, 135M parameter models take around 5s per token input/output. Anything higher will likely be unreasonably slow.

## Inspiration and Credits

Thank you to the following for inspiration and reference:
* [ading2210's DoomPDF](https://github.com/ading2210/doompdf)
* [rahuldshetty's llm.js](https://github.com/rahuldshetty/llm.js)

Thank you to the following for creating the tiny LLMs that power llm.pdf:
* [EleutherAI's pythia models](https://github.com/EleutherAI/pythia)
* [Ronen Eldan and Yuanzhi Li's TinyStories LLM](https://arxiv.org/abs/2305.07759)
* [arnir0's Tiny-LLM](https://arxiv.org/abs/2305.07759)
## BILA Fast Chat PDF
[Fast Chat web](https://xulytiengviet.github.io/llmpdf/fast/) · [PDF](https://xulytiengviet.github.io/llmpdf/builds/BILA-CVNSS4-Chat-Fast.pdf) · [source](native-pdf/fast/README.md).

## Micro-264
[Fast Chat 264](https://xulytiengviet.github.io/llmpdf/website/fast264/) · [PDF 264](https://xulytiengviet.github.io/llmpdf/builds/BILA-CVNSS4-Chat-264.pdf) · [Source](native-pdf/fast264/README.md)

## BILA DocAI v0.5
[Document-native demo](https://xulytiengviet.github.io/llmpdf/website/docai/) · [Compiler and benchmark](docai/README.md). Evidence-first deterministic QA, optional PaddleOCR import; external ranking unmeasured.

## Universal PDF Analyzer v0.6
[Upload PDF locally](https://xulytiengviet.github.io/llmpdf/website/analyzer/) · [source and scope](docai/v06/README.md).
