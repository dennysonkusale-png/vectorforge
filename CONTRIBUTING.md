# Contributing to VectorForge

Thanks for taking a look. This repo is small, so contributions are easy to reason about.

## Ways to help

- **Improve an engine prompt.** The six system prompts live in `prompts/vectorforge-engines.md` and `live-app/prompts.py`. Better rules, clearer structure, fewer failure modes — all welcome.
- **Add an engine.** A new specialised engine (e.g. a transit-map or data-table engine) is a good first contribution. Add it to the prompt doc, `live-app/prompts.py`, and `live-app/mockart.py`.
- **Improve the converter.** `live-app/convert.py` turns SVG into PDF/EPS/DXF. Better DXF fidelity (arcs, text, stroke width where supported) is a known gap.
- **Fix a bug or tighten the UI.** The studio UI is one file: `live-app/static/index.html`.
- **Add an example.** A generated set under `live-app/examples/` is welcome — keep it small.

## Ground rules

- **No raster output.** Everything stays vector. Do not add a code path that embeds or rasterises an image.
- **Keep the output contract intact.** One fenced code block, valid standalone SVG, named layers, no prose in the file.
- **Never commit a key.** Keys come from the environment (`LLM_API_KEY`, etc.). `.env` is gitignored — keep it that way.
- **Keep the mock path working.** `python3 live-app/test_live.py` must pass with no API key set.

## Before you open a PR

```bash
cd live-app
python3 test_live.py     # 24 engine × format checks
```

If you changed a prompt, describe what you tested it against (model, subject) in the PR body.

## Reporting an issue

Include: the engine, the subject, the format, and the response you got (or a screenshot). If a conversion fails, say which format and paste the error.

## Licence

By contributing you agree your work is released under the MIT licence (see `LICENSE`).
