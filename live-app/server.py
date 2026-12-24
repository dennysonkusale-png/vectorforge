"""VectorForge live app — local server.

Zero third-party web framework: stdlib http.server + urllib only.
The model key is read from the environment and is NEVER hardcoded.

  Run in mock mode (no key needed):
      python3 server.py
  Run against a real model (OpenAI-compatible endpoint):
      export LLM_API_KEY=...            # your key
      export LLM_BASE_URL=https://api.openai.com/v1
      export LLM_MODEL=gpt-4o-mini
      python3 server.py

Then open http://127.0.0.1:8000
"""

import base64
import json
import os
import re
import tempfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib import request as urlreq
from urllib import error as urlerr

import prompts
import convert
import mockart

HOST = os.environ.get("VF_HOST", "127.0.0.1")
PORT = int(os.environ.get("VF_PORT", "8000"))
API_KEY = os.environ.get("LLM_API_KEY") or os.environ.get("OPENAI_API_KEY") or ""
BASE_URL = os.environ.get("LLM_BASE_URL", "https://api.openai.com/v1").rstrip("/")
MODEL = os.environ.get("LLM_MODEL", "gpt-4o-mini")
TIMEOUT = int(os.environ.get("LLM_TIMEOUT", "120"))
MOCK = not API_KEY
STATIC_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static")

ENGINE_CANVAS = {
    "icon": "1000 x 1000",
    "logo": "1000 x 1000",
    "diagram": "1920 x 1080",
    "map": "1920 x 1080",
    "chart": "1200 x 800",
    "ui": "390 x 844",
}
ENGINE_FILE = {
    "icon": "icon-cloud-upload",
    "logo": "logo-nova-studio",
    "diagram": "diagram-validation-flow",
    "map": "map-city-centre",
    "chart": "chart-monthly-volume",
    "ui": "ui-dashboard-mobile",
}

SVG_FENCE = re.compile(r"```(?:svg|xml)?\s*(.*?)```", re.DOTALL | re.IGNORECASE)
SVG_TAG = re.compile(r"<svg[\s\S]*?</svg>", re.IGNORECASE)


def extract_svg(text):
    """Pull a single SVG document out of a model reply."""
    if not text:
        raise ValueError("Empty model response.")
    m = SVG_FENCE.search(text)
    candidate = m.group(1).strip() if m else text
    m2 = SVG_TAG.search(candidate)
    if not m2:
        raise ValueError("No <svg>...</svg> document found in the response.")
    return m2.group(0)


def call_model(messages):
    """Call an OpenAI-compatible chat-completions endpoint."""
    payload = json.dumps({
        "model": MODEL,
        "messages": messages,
        "temperature": 0.4,
    }).encode("utf-8")
    req = urlreq.Request(
        BASE_URL + "/chat/completions",
        data=payload,
        headers={
            "Content-Type": "application/json",
            "Authorization": "Bearer " + API_KEY,
        },
        method="POST",
    )
    try:
        with urlreq.urlopen(req, timeout=TIMEOUT) as resp:
            body = json.loads(resp.read().decode("utf-8"))
    except urlerr.HTTPError as exc:
        detail = exc.read().decode("utf-8", "replace")[:400]
        raise RuntimeError("Model API error %s: %s" % (exc.code, detail)) from exc
    except Exception as exc:
        raise RuntimeError("Could not reach the model endpoint: %s" % exc) from exc
    try:
        return body["choices"][0]["message"]["content"]
    except Exception as exc:
        raise RuntimeError("Unexpected model response shape.") from exc


def header_line(engine, fmt, brand, mode):
    pal = (brand or {}).get("palette", {}) or {}
    parts = ["engine: " + engine, "format: ." + fmt]
    if engine in ("diagram", "map", "chart", "ui"):
        parts.append("output: see file")
    parts.append("mode: " + mode)
    return " · ".join(parts)


class Handler(BaseHTTPRequestHandler):
    server_version = "VectorForge/1.0"

    def log_message(self, *args):
        pass  # keep the console quiet

    def _send(self, code, body, ctype="application/json"):
        if isinstance(body, str):
            body = body.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _json(self, code, obj):
        self._send(code, json.dumps(obj))

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            try:
                with open(os.path.join(STATIC_DIR, "index.html"), "rb") as fh:
                    return self._send(200, fh.read(), "text/html; charset=utf-8")
            except OSError:
                return self._send(500, "index.html missing", "text/plain")
        if self.path == "/api/health":
            return self._json(200, {
                "ok": True,
                "mode": "mock" if MOCK else "live",
                "model": MODEL if not MOCK else None,
                "formats": convert.SUPPORTED,
                "engines": list(prompts.ROLES.keys()),
            })
        return self._json(404, {"ok": False, "error": "not found"})

    def do_POST(self):
        if self.path != "/api/generate":
            return self._json(404, {"ok": False, "error": "not found"})
        try:
            length = int(self.headers.get("Content-Length", "0"))
            data = json.loads(self.rfile.read(length) or b"{}")
        except Exception:
            return self._json(400, {"ok": False, "error": "invalid JSON body"})

        engine = str(data.get("engine", "icon")).lower()
        if engine not in prompts.ROLES:
            engine = "icon"
        subject = str(data.get("subject", "")).strip() or "an abstract mark"
        # A long prompt pasted in the UI arrives as an attached prompt.txt.
        subject_file = data.get("subject_file") or {}
        subject_file_name = ""
        if isinstance(subject_file, dict):
            sf_content = str(subject_file.get("content") or "").strip()
            if sf_content:
                subject = sf_content
                subject_file_name = str(subject_file.get("name") or "prompt.txt")
        fmt = str(data.get("format", "svg")).lower().lstrip(".")
        if fmt not in convert.SUPPORTED:
            fmt = "svg"
        brand = data.get("brand") or {}
        brand.setdefault("canvas", ENGINE_CANVAS.get(engine, "1000 x 1000"))

        mode = "mock" if MOCK else "live"
        try:
            if MOCK:
                svg = mockart.build(engine, brand)
                note = "mock artwork (no API key set) — set LLM_API_KEY for a real model call"
            else:
                messages = prompts.build_messages(engine, subject, fmt, brand)
                raw = call_model(messages)
                svg = extract_svg(raw)
                note = "generated by " + MODEL
        except Exception as exc:
            return self._json(502, {"ok": False, "error": str(exc), "mode": mode})

        svg_bytes = svg.encode("utf-8")
        filename = ENGINE_FILE.get(engine, "vectorforge") + "." + fmt
        try:
            tmpdir = tempfile.mkdtemp(prefix="vf_")
            out_path = os.path.join(tmpdir, filename)
            convert.convert(svg_bytes, fmt, out_path)
            with open(out_path, "rb") as fh:
                file_bytes = fh.read()
        except convert.ConvertError as exc:
            return self._json(422, {"ok": False, "error": str(exc), "mode": mode})
        except Exception as exc:
            return self._json(500, {"ok": False, "error": "conversion failed: %s" % exc, "mode": mode})

        if subject_file_name:
            note += " · prompt from " + subject_file_name

        return self._json(200, {
            "ok": True,
            "mode": mode,
            "engine": engine,
            "format": fmt,
            "filename": filename,
            "mimetype": convert.MIME.get(fmt, "application/octet-stream"),
            "header": header_line(engine, fmt, brand, mode),
            "note": note,
            "subject_file": subject_file_name or None,
            "svg": svg,
            "bytes": len(file_bytes),
            "file_b64": base64.b64encode(file_bytes).decode("ascii"),
        })


def main():
    if MOCK:
        print("VectorForge: MOCK mode (no LLM_API_KEY). Full loop works; artwork is canned.")
    else:
        print("VectorForge: LIVE mode -> %s (%s)" % (BASE_URL, MODEL))
    print("Serving on http://%s:%d  (Ctrl+C to stop)" % (HOST, PORT))
    ThreadingHTTPServer((HOST, PORT), Handler).serve_forever()


if __name__ == "__main__":
    main()
