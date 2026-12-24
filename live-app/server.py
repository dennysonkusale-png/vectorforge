"""VectorForge live app — local server.

Zero third-party web framework: stdlib http.server + urllib only.
The model key is read from the request (the UI's API-key field) or, if absent,
from the environment. It is NEVER hardcoded and never logged.

  Start it:
      python3 server.py
  Then open http://127.0.0.1:8000 and paste an API key in the UI.
  Or set one in the environment:
      export LLM_API_KEY=...
      export LLM_BASE_URL=https://api.openai.com/v1
      export LLM_MODEL=gpt-4o-mini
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
import providers

HOST = os.environ.get("VF_HOST", "127.0.0.1")
PORT = int(os.environ.get("VF_PORT", "8000"))
API_KEY = os.environ.get("LLM_API_KEY") or os.environ.get("OPENAI_API_KEY") or ""
BASE_URL = os.environ.get("LLM_BASE_URL", "https://api.openai.com/v1").rstrip("/")
MODEL = os.environ.get("LLM_MODEL", "gpt-4o-mini")
TIMEOUT = int(os.environ.get("LLM_TIMEOUT", "120"))
STATIC_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static")

ENGINE_CANVAS = {
    "icon": "1000 x 1000",
    "logo": "1000 x 1000",
    "diagram": "1920 x 1080",
    "map": "1920 x 1080",
    "chart": "1200 x 800",
    "ui": "390 x 844",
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


def slugify(text, n=28):
    """Filename-safe slug from the prompt."""
    s = re.sub(r"[^a-z0-9]+", "-", str(text or "").lower()).strip("-")
    s = s[:n].rstrip("-")
    return s or "vectorforge"


def call_model(messages, api_key, base_url, model):
    """Call an OpenAI-compatible chat-completions endpoint."""
    payload = json.dumps({
        "model": model,
        "messages": messages,
        "temperature": 0.4,
    }).encode("utf-8")
    url = base_url.rstrip("/") + "/chat/completions"
    req = urlreq.Request(
        url,
        data=payload,
        headers={
            "Content-Type": "application/json",
            "Accept": "application/json",
            "Authorization": "Bearer " + api_key,
            # Some providers sit behind Cloudflare, which rejects Python's
            # default urllib User-Agent with HTTP 403 (error code 1010).
            "User-Agent": "VectorForge/1.5",
        },
        method="POST",
    )
    try:
        with urlreq.urlopen(req, timeout=TIMEOUT) as resp:
            body = json.loads(resp.read().decode("utf-8"))
    except urlerr.HTTPError as exc:
        detail = exc.read().decode("utf-8", "replace")[:400]
        raise RuntimeError("HTTP %s from %s (model %s): %s" % (exc.code, url, model, detail)) from exc
    except Exception as exc:
        raise RuntimeError("Could not reach %s: %s" % (url, exc)) from exc
    try:
        return body["choices"][0]["message"]["content"]
    except Exception as exc:
        raise RuntimeError("Unexpected model response shape.") from exc



def test_connection(api_key, base_url, model):
    """Send one tiny chat request and report the exact outcome."""
    payload = json.dumps({
        "model": model,
        "messages": [{"role": "user", "content": "Reply with the word OK."}],
        "max_tokens": 8,
        "temperature": 0,
    }).encode("utf-8")
    req = urlreq.Request(
        base_url.rstrip("/") + "/chat/completions",
        data=payload,
        headers={
            "Content-Type": "application/json",
            "Accept": "application/json",
            "Authorization": "Bearer " + api_key,
            "User-Agent": "VectorForge/1.5",
        },
        method="POST",
    )
    try:
        with urlreq.urlopen(req, timeout=30) as resp:
            body = json.loads(resp.read().decode("utf-8"))
        try:
            reply = body["choices"][0]["message"]["content"][:80]
        except Exception:
            reply = json.dumps(body)[:80]
        return {"ok": True, "status": 200, "detail": "reply: " + str(reply)}
    except urlerr.HTTPError as exc:
        detail = exc.read().decode("utf-8", "replace")[:400]
        return {"ok": False, "status": exc.code, "detail": detail}
    except Exception as exc:
        return {"ok": False, "status": 0, "detail": str(exc)}


def header_line(engine, fmt, brand):
    parts = ["engine: " + engine, "format: ." + fmt]
    if engine in ("diagram", "map", "chart", "ui"):
        parts.append("output: see file")
    return " · ".join(parts)


class Handler(BaseHTTPRequestHandler):
    server_version = "VectorForge/1.2"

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
        if self.path == "/api/providers":
            return self._json(200, providers.catalog())
        if self.path == "/api/providers/full":
            try:
                return self._json(200, providers.full_catalog())
            except Exception as exc:
                return self._json(502, {"ok": False, "error": str(exc)})
        if self.path == "/api/health":
            return self._json(200, {
                "ok": True,
                "has_key": bool(API_KEY),
                "model": MODEL,
                "base_url": BASE_URL,
                "formats": convert.SUPPORTED,
                "engines": list(prompts.ROLES.keys()),
            })
        return self._json(404, {"ok": False, "error": "not found"})

    def do_POST(self):
        if self.path not in ("/api/generate", "/api/test"):
            return self._json(404, {"ok": False, "error": "not found"})
        try:
            length = int(self.headers.get("Content-Length", "0"))
            data = json.loads(self.rfile.read(length) or b"{}")
        except Exception:
            return self._json(400, {"ok": False, "error": "invalid JSON body"})

        if self.path == "/api/test":
            llm = data.get("llm") or {}
            api_key = str(llm.get("api_key") or "").strip() or API_KEY
            base_url = (str(llm.get("base_url") or "").strip() or BASE_URL).rstrip("/")
            model = str(llm.get("model") or "").strip() or MODEL
            if not api_key:
                return self._json(400, {"ok": False, "error": "No API key entered."})
            return self._json(200, test_connection(api_key, base_url, model))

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

        # Model settings: request (UI key field) overrides the environment.
        llm = data.get("llm") or {}
        api_key = str(llm.get("api_key") or "").strip() or API_KEY
        base_url = (str(llm.get("base_url") or "").strip() or BASE_URL).rstrip("/")
        model = str(llm.get("model") or "").strip() or MODEL
        if not api_key:
            return self._json(400, {
                "ok": False,
                "error": "No API key configured. Paste one in the API key field, or set LLM_API_KEY.",
            })

        try:
            messages = prompts.build_messages(engine, subject, fmt, brand)
            raw = call_model(messages, api_key, base_url, model)
            svg = extract_svg(raw)
            note = "generated by " + model
        except Exception as exc:
            return self._json(502, {"ok": False, "error": str(exc)})

        svg_bytes = svg.encode("utf-8")
        filename = engine + "-" + slugify(subject) + "." + fmt
        try:
            tmpdir = tempfile.mkdtemp(prefix="vf_")
            out_path = os.path.join(tmpdir, filename)
            convert.convert(svg_bytes, fmt, out_path)
            with open(out_path, "rb") as fh:
                file_bytes = fh.read()
        except convert.ConvertError as exc:
            return self._json(422, {"ok": False, "error": str(exc)})
        except Exception as exc:
            return self._json(500, {"ok": False, "error": "conversion failed: %s" % exc})

        if subject_file_name:
            note += " · prompt from " + subject_file_name

        return self._json(200, {
            "ok": True,
            "engine": engine,
            "format": fmt,
            "filename": filename,
            "mimetype": convert.MIME.get(fmt, "application/octet-stream"),
            "header": header_line(engine, fmt, brand),
            "note": note,
            "model": model,
            "subject_file": subject_file_name or None,
            "svg": svg,
            "bytes": len(file_bytes),
            "file_b64": base64.b64encode(file_bytes).decode("ascii"),
        })


def main():
    if API_KEY:
        print("VectorForge: LLM_API_KEY found in the environment -> %s (%s)" % (BASE_URL, MODEL))
    else:
        print("VectorForge: no key in the environment — paste an API key in the UI, or set LLM_API_KEY.")
    print("Serving on http://%s:%d  (Ctrl+C to stop)" % (HOST, PORT))
    ThreadingHTTPServer((HOST, PORT), Handler).serve_forever()


if __name__ == "__main__":
    main()
