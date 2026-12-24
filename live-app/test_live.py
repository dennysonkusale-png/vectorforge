import json, threading, base64, sys
from http.server import ThreadingHTTPServer
from urllib import request as R
import server

PORT = 8731
srv = ThreadingHTTPServer(("127.0.0.1", PORT), server.Handler)
t = threading.Thread(target=srv.serve_forever, daemon=True); t.start()
base = f"http://127.0.0.1:{PORT}"

def get(p):
    with R.urlopen(base+p, timeout=30) as r: return json.loads(r.read())
def post(p, obj):
    req = R.Request(base+p, data=json.dumps(obj).encode(), headers={"Content-Type":"application/json"})
    with R.urlopen(req, timeout=60) as r: return json.loads(r.read())

h = get("/api/health")
print("health:", h["mode"], "| formats:", h["formats"], "| engines:", len(h["engines"]))

ok = 0; fail = 0
for eng in h["engines"]:
    for f in ["svg","pdf","eps","dxf"]:
        j = post("/api/generate", {"engine":eng, "subject":"test", "format":f,
                 "brand":{"palette":{"primary":"#0E7490","secondary":"#0B2A4A","accent":"#F59E0B"},"stroke":9}})
        if not j.get("ok"):
            print(f"  FAIL {eng:8s} .{f:3s} -> {j.get('error')}"); fail += 1; continue
        raw = base64.b64decode(j["file_b64"])
        head = raw[:5]
        good = (f=="svg" and head.startswith(b"<svg")) or (f=="pdf" and raw[:4]==b"%PDF") \
               or (f=="eps" and raw[:4]==b"%!PS") or (f=="dxf" and b"SECTION" in raw[:200])
        print(f"  {'ok  ' if good else 'BAD '} {eng:8s} .{f:3s} {j['bytes']:>6} bytes  {j['filename']}")
        ok += 1 if good else 0; fail += 0 if good else 1

print(f"\n{ok} passed, {fail} failed")

# long prompt attached as prompt.txt
long_prompt = "A detailed icon prompt. " * 40
j = post("/api/generate", {"engine":"icon", "subject":"", "format":"svg",
                           "subject_file":{"name":"prompt.txt", "content":long_prompt}})
ok2 = bool(j.get("ok")) and j.get("subject_file") == "prompt.txt" and "prompt from prompt.txt" in j.get("note","")
print(("  ok   " if ok2 else "  FAIL ") + "prompt.txt attachment -> subject_file=%r" % j.get("subject_file"))
if not ok2: fail += 1
else: ok += 1

print(f"{ok} passed, {fail} failed")
srv.shutdown()
