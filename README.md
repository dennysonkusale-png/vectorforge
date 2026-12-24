# VectorForge

Prompt + tooling for an LLM that produces **vector graphics** — SVG, PDF, EPS, DXF, and Illustrator-ready output — instead of raster images.

An LLM emits text, so the honest way to hit these formats is: **the model writes SVG**, and a converter derives the rest. This repo contains the prompts, a static prototype, a working local app, and a proof that the format pipeline holds.

![VectorForge studio](docs/studio.png)

## What's here

```
prompts/
  vectorforge-prompt.md     one combined prompt with a generate / trace mode switch
  vectorforge-engines.md    six specialised engines + shared brand block & output contract
prototype/
  index.html                static interactive prototype (no server, opens in a browser)
live-app/
  server.py                 local server: prompt → model → SVG → converted file
  prompts.py                the six engine system prompts
  mockart.py                canned SVG for mock mode (no key needed)
  convert.py                SVG → PDF / EPS / PNG / DXF
  static/index.html         the studio UI
  test_live.py              24 engine × format end-to-end checks
  examples/                 a sample map in all four formats
  README.md                 app-specific docs
docs/
  proof-sheet.png           SVG vs PDF vs DXF render comparison
```

## The six engines

| Engine | Produces |
|--------|----------|
| **IconForge** | single-subject icons and pictograms |
| **LogoForge** | wordmarks, lettermarks, combination marks |
| **DiagramForge** | technical, blueprint, flowchart, architecture diagrams |
| **MapForge** | street, topographic, transit, thematic, illustrated maps |
| **ChartForge** | accurate data visualisation (bars start at zero, area-scaled marks) |
| **UIForge** | wireframes, screen mockups, components, user flows |

All six read from one **brand block** (palette, typography, stroke weight, canvas) and one **output contract** (vector only, no raster, named layers, validated markup).

## Long prompts

Paste a long prompt into the **Subject** field and it is attached automatically as `prompt.txt` (shown as a chip with its char and line count). The server reads the subject from that file. Prompts over 300 characters, or containing a line break, attach this way.

## Voice prompt

The mic button next to **Subject** uses the browser's Web Speech API (Chrome, Edge, Safari) to dictate your prompt. A short phrase fills the field; a long spoken prompt is attached as `prompt.txt` just like a long paste. The button is hidden where the browser has no speech support (e.g. Firefox).

## Quick start

**Try the prototype** — open `prototype/index.html` in a browser. No server needed.

**Run the live app**:

```bash
cd live-app
./run.sh              # installs deps, starts the server
# open http://127.0.0.1:8000
```

It starts in **mock mode** with no key: the full request → convert → download loop works, artwork is a canned sample. To use a real model:

```bash
export LLM_API_KEY=...                        # your key
export LLM_BASE_URL=https://api.openai.com/v1 # or any OpenAI-compatible endpoint
export LLM_MODEL=gpt-4o-mini
python3 server.py
```

The key is read from the environment only — never written to disk, never logged.

## Make shortcuts

```bash
make install    # install live-app deps
make run        # start the live app
make test       # 24 engine x format checks
make prototype  # open the static prototype
```

**Test it**:

```bash
cd live-app
python3 test_live.py
```

Runs every engine against every format and checks file signatures (`<svg`, `%PDF`, `%!PS`, DXF `SECTION`).

## Format notes

- **SVG** is the native output — plain-text vector, editable in Illustrator/Inkscape.
- **PDF / EPS** are derived with `cairosvg`, true vector, no rasterisation.
- **DXF** is line geometry with no stroke width, so strokes come through as thin outlines — correct, not a defect.
- **`.ai`** — modern Illustrator files are PDF-compatible: open the generated PDF in Illustrator and re-save for a native `.ai` with identical geometry.

## Requirements

Python 3.10+, plus `cairosvg`, `ezdxf`, `svgelements` (see `live-app/requirements.txt`).

## Licence

MIT — use it, fork it, ship it.
