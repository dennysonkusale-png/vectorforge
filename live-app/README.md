# VectorForge — Live App

A small local app that turns a subject + brand tokens into a real vector file.
It builds the engine prompt, calls a language model, extracts the SVG the model
returns, and converts it server-side into `.svg`, `.pdf`, `.eps` or `.dxf` — no
rasterisation at any step.

```
browser  →  POST /api/generate  →  prompt built  →  model
                                             ↓
                                       SVG extracted
                                             ↓
                       cairosvg / ezdxf  →  .pdf .eps .dxf  →  download
```

## Run it

```bash
cd vf-live
./run.sh                 # installs deps and starts the server
# then open http://127.0.0.1:8000
```

Paste an **API key** in the **Model** panel on the left (saved in the browser's
localStorage) — or set it in the environment:

```bash
export LLM_API_KEY=...                        # your key
export LLM_BASE_URL=https://api.openai.com/v1 # or your provider
export LLM_MODEL=gpt-4o-mini
python3 server.py
```

With a key, Generate calls the model for real. With no key, Generate refuses with
a clear message — there is no canned artwork in the app.

The key is read from the request or the environment only. It is never written to
disk, never logged, and never sent anywhere except the model endpoint you name.

## Files

| File | Role |
|------|------|
| `server.py` | stdlib HTTP server: `/`, `/api/health`, `/api/generate` |
| `prompts.py` | the six engine system prompts + shared output contract |
| `convert.py` | SVG → PDF / EPS / PNG / DXF |
| `static/index.html` | the studio UI |
| `test_live.py` | end-to-end test with a stub model (all engines × formats) |

## Endpoints

- `GET /api/health` → `{mode, model, formats, engines}`
- `POST /api/generate` → `{engine, subject, format, brand}` →
  `{ok, svg, filename, mimetype, file_b64, header, note, bytes}`

## Test

```bash
python3 test_live.py
```

Runs every engine against every format and checks the file signatures
(`<svg`, `%PDF`, `%!PS`, DXF `SECTION`).

## Notes and limits

- **`.ai`** — modern Illustrator files are PDF-compatible. Open the generated
  `.pdf` in Illustrator and re-save to get a native `.ai`; the geometry is identical.
- **`.dxf`** — DXF is a line-geometry format with no stroke width, so strokes come
  through as thin outlines. That is correct, not a defect.
- **Model quality** — the app guarantees the format conversion; the *artistic*
  quality of the SVG depends on the model you point it at.
- **Fonts** — text is emitted as text with generic font fallbacks. For a
  font-independent file, outline the text in Illustrator/Inkscape after opening.
