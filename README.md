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
  convert.py                SVG → PDF / EPS / PNG / DXF
  static/index.html         the studio UI
  test_live.py              end-to-end checks (stub model + all formats)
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

## Free providers

The **Model** panel has a provider picker: choose a provider and a model, and the Base URL fills itself in. The catalog is curated from [free-llm.com](https://free-llm.com) (snapshot 2026-12-23) and ships in `live-app/providers.py`:

| Provider | Free tier | Get a key |
|---|---|---|
| Google AI Studio (Gemini) | varies by model | https://aistudio.google.com/app/apikey |
| Groq | 10 req/min · 100 req/day | https://console.groq.com/keys |
| OpenRouter | 20 req/min · 50 req/day | https://openrouter.ai/keys |
| Cohere (trial) | 20 req/min · 1,000/month | https://dashboard.cohere.com/api-keys |
| Cloudflare Workers AI | 10,000 neurons/day | https://dash.cloudflare.com/profile/api-tokens |
| Kilo AI Gateway | 200 req/hour | https://ai-gateway.kilo.ai |
| Pollinations.ai | Quest Pollen | https://free-llm.com/provider/pollinations-ai |
| Vaaya | 30 req/min · 200K tokens/day | https://free-llm.com/provider/vaaya |
| AI Horde | queue-based, no signup | https://aihorde.net/register |
| AIHubMix | 5 req/min · 100 req/day | https://free-llm.com/provider/aihubmix |
| AetherComputee | 5 req/min · 5M tokens/day | https://free-llm.com/provider/aethercomputee |

Free tiers change weekly — check the provider's page before relying on one. The **Custom** entry takes any other OpenAI-compatible endpoint.

Two buttons sit under the picker:
- **Test connection** — sends one tiny request and shows the exact HTTP status and provider message (use this first when a provider fails).
- **Load full catalog** — fetches the live free-llm.com catalog (80+ providers, needs network).

Note: the app sends its own User-Agent (`VectorForge/1.5`); some providers behind Cloudflare reject Python's default urllib User-Agent with HTTP 403 (error code 1010).

## Quick start

**Try the prototype** — open `prototype/index.html` in a browser. No server needed; it calls the model from the browser, so paste an API key in the Model panel (SVG output only).

**Run the live app**:

```bash
cd live-app
./run.sh              # installs deps, starts the server
# open http://127.0.0.1:8000
```

**Add your API key** in the **Model** panel on the left (it is kept in your browser's localStorage), or set it in the environment:

```bash
export LLM_API_KEY=...                        # your key
export LLM_BASE_URL=https://api.openai.com/v1 # or any OpenAI-compatible endpoint
export LLM_MODEL=gpt-4o-mini
python3 server.py
```

With a key the app calls the model for real: your prompt goes in, a fresh SVG comes back, and it is converted to your chosen format. With no key, Generate refuses with a clear message — there is no canned artwork.

## Make shortcuts

```bash
make install    # install live-app deps
make run        # start the live app
make test       # end-to-end checks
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
