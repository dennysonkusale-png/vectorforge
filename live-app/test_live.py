"""End-to-end checks for the live app.

Starts the VectorForge server and a small stub model (an OpenAI-compatible
chat-completions endpoint) in-process, then exercises the real request path:
prompt -> model call -> SVG extraction -> conversion -> download.

The stub returns an SVG that embeds the prompt, so different prompts must
produce different files. It is a test double for the model, not mock artwork.
"""

import json
import threading
import base64
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib import request as R

import server

PORT = 8731
STUB_PORT = 8790

stub_calls = []


class StubModel(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _cors(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "*")
        self.send_header("Access-Control-Allow-Methods", "POST, OPTIONS")

    def do_OPTIONS(self):
        self.send_response(204)
        self._cors()
        self.end_headers()

    def do_POST(self):
        n = int(self.headers.get("Content-Length", "0"))
        body = json.loads(self.rfile.read(n) or b"{}")
        msgs = body.get("messages", [])
        user = ""
        for m in msgs:
            if m.get("role") == "user":
                user = m.get("content", "")
        subject = user.split("SUBJECT:")[-1].split("\n")[0].strip() if "SUBJECT:" in user else "unknown"
        stub_calls.append({"subject": subject, "model": body.get("model")})
        safe = subject.replace("&", "").replace("<", "").replace(">", "")[:24]
        svg = (
            '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200">'
            '<rect width="200" height="200" fill="#1A73E8"/>'
            '<text x="10" y="110" font-size="16" fill="#fff">' + safe + '</text>'
            '</svg>'
        )
        content = "```svg\n" + svg + "\n```"
        data = json.dumps({"choices": [{"message": {"content": content}}]}).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self._cors()
        self.end_headers()
        self.wfile.write(data)


stub = ThreadingHTTPServer(("127.0.0.1", STUB_PORT), StubModel)
threading.Thread(target=stub.serve_forever, daemon=True).start()

srv = ThreadingHTTPServer(("127.0.0.1", PORT), server.Handler)
threading.Thread(target=srv.serve_forever, daemon=True).start()
base = f"http://127.0.0.1:{PORT}"

LLM = {"api_key": "test-key", "base_url": f"http://127.0.0.1:{STUB_PORT}/v1", "model": "stub-model"}
BRAND = {"palette": {"primary": "#0E7490", "secondary": "#0B2A4A", "accent": "#F59E0B"}, "stroke": 9}


def get(p):
    with R.urlopen(base + p, timeout=30) as r:
        return json.loads(r.read())


def post(p, obj):
    req = R.Request(base + p, data=json.dumps(obj).encode(), headers={"Content-Type": "application/json"})
    with R.urlopen(req, timeout=60) as r:
        return json.loads(r.read())


ok = 0
fail = 0


def check(name, cond, detail=""):
    global ok, fail
    print(("  ok   " if cond else "  FAIL ") + name + (("  " + detail) if detail else ""))
    ok += 1 if cond else 0
    fail += 0 if cond else 1


h = get("/api/health")
print("health:", h["has_key"], "| formats:", h["formats"], "| engines:", len(h["engines"]))
check("health lists 6 engines", len(h["engines"]) == 6)

# 1. no key -> clear 400, no artwork
try:
    post("/api/generate", {"engine": "icon", "subject": "a star", "format": "svg"})
    check("no key is refused", False)
except Exception as exc:
    code = getattr(exc, "code", 0)
    check("no key is refused", code == 400, "HTTP %s" % code)

# 2. every engine x format, through the stub model
for eng in h["engines"]:
    for f in ["svg", "pdf", "eps", "dxf"]:
        j = post("/api/generate", {"engine": eng, "subject": "test " + eng, "format": f, "brand": BRAND, "llm": LLM})
        if not j.get("ok"):
            check(f"{eng} .{f}", False, str(j.get("error")))
            continue
        raw = base64.b64decode(j["file_b64"])
        good = ((f == "svg" and raw[:4] == b"<svg") or (f == "pdf" and raw[:4] == b"%PDF")
                or (f == "eps" and raw[:4] == b"%!PS") or (f == "dxf" and b"SECTION" in raw[:200]))
        check(f"{eng} .{f}", good, "%d bytes" % j["bytes"])

# 3. different prompts -> different files
a = post("/api/generate", {"engine": "icon", "subject": "a red star", "format": "svg", "brand": BRAND, "llm": LLM})
b = post("/api/generate", {"engine": "icon", "subject": "a green leaf", "format": "svg", "brand": BRAND, "llm": LLM})
check("prompt reaches the model", stub_calls[-1]["subject"] == "a green leaf", repr(stub_calls[-1]["subject"]))
check("different prompts -> different SVG", a["svg"] != b["svg"])
check("different prompts -> different filename", a["filename"] != b["filename"], a["filename"] + " / " + b["filename"])
check("filename is derived from the prompt", "green-leaf" in b["filename"], b["filename"])

# 4. long prompt attached as prompt.txt still works
long_prompt = "A detailed icon prompt. " * 40
j = post("/api/generate", {"engine": "icon", "subject": "", "format": "svg", "brand": BRAND,
                           "llm": LLM, "subject_file": {"name": "prompt.txt", "content": long_prompt}})
check("prompt.txt attachment used as subject", j.get("subject_file") == "prompt.txt" and j.get("ok"))

# 5. model error is surfaced
bad = dict(LLM); bad["api_key"] = "x"; bad["base_url"] = "http://127.0.0.1:1/v1"
try:
    post("/api/generate", {"engine": "icon", "subject": "x", "format": "svg", "brand": BRAND, "llm": bad})
    check("bad endpoint surfaces an error", False)
except Exception as exc:
    check("bad endpoint surfaces an error", getattr(exc, "code", 0) == 502, "HTTP %s" % getattr(exc, "code", 0))

# 6. /api/test reports the connection result
t = post("/api/test", {"llm": LLM})
check("/api/test ok with a working endpoint", bool(t.get("ok")) and t.get("status") == 200, str(t.get("detail"))[:40])
bad_t = post("/api/test", {"llm": {"api_key": "k", "base_url": "http://127.0.0.1:1/v1", "model": "m"}})
check("/api/test reports a bad endpoint", (not bad_t.get("ok")) and bad_t.get("status") == 0)

print(f"\n{ok} passed, {fail} failed")
srv.shutdown()
stub.shutdown()
