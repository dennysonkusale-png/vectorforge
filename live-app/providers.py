"""Free LLM provider catalog for VectorForge.

Two lists:
  PROVIDERS      curated, shipped with the app (works offline)
  full_catalog()  fetched live from free-llm.com (needs network)

Curated from the free-llm.com catalog (https://free-llm.com), snapshot
2026-12-23. Every entry here is OpenAI-compatible, so it works with the
`base_url + /chat/completions` call the app makes.

Free tiers change often — check the provider's page (key_url) before relying
on one. `key_url` is where to get a key; `key_help` is the directory page with
limits and notes.
"""

CATALOG_DATE = "2026-12-23"

PROVIDERS = [
    {
        "id": "google-ai-studio",
        "name": "Google AI Studio (Gemini)",
        "base_url": "https://generativelanguage.googleapis.com/v1beta/openai",
        "key_url": "https://aistudio.google.com/app/apikey",
        "key_help": "https://free-llm.com/provider/google-ai-studio",
        "models": ["gemini-3.8-flash", "gemini-3-flash-preview", "gemma-4-26b-a4b-it", "gemma-4-31b-it"],
        "limits": "Varies by model — per-model limits are shown in AI Studio",
        "signup": "free account · no card",
        "note": "Free-tier prompts may be used to improve Google's products.",
    },
    {
        "id": "groq",
        "name": "Groq",
        "base_url": "https://api.groq.com/openai/v1",
        "key_url": "https://console.groq.com/keys",
        "key_help": "https://free-llm.com/provider/groq-cloud",
        "models": ["openai/gpt-oss-120b", "openai/gpt-oss-20b", "qwen/qwen3.8-27b"],
        "limits": "10 req/min · 100 req/day · 200K tokens/day",
        "signup": "free account · phone verification",
        "note": "Very fast (LPU hardware). Good default for icons.",
    },
    {
        "id": "openrouter",
        "name": "OpenRouter (free models)",
        "base_url": "https://openrouter.ai/api/v1",
        "key_url": "https://openrouter.ai/keys",
        "key_help": "https://free-llm.com/provider/openrouter",
        "models": [],
        "limits": "20 req/min · 50 req/day (1,000/day after $10 credit)",
        "signup": "free account · no card",
        "note": "Model ids ending in :free cost nothing — browse openrouter.ai/models and type the id.",
    },
    {
        "id": "cohere",
        "name": "Cohere (trial key)",
        "base_url": "https://api.cohere.ai/compatibility/v1",
        "key_url": "https://dashboard.cohere.com/api-keys",
        "key_help": "https://free-llm.com/provider/cohere",
        "models": ["command-a-03-2025", "command-a-vision-07-2025", "north-mini-code-1.0"],
        "limits": "20 req/min · 1,000 calls/month",
        "signup": "free account · no card",
        "note": "Trial key is for testing and non-commercial use.",
    },
    {
        "id": "cloudflare-workers-ai",
        "name": "Cloudflare Workers AI",
        "base_url": "https://api.cloudflare.com/client/v4/accounts/{account_id}/ai/v1",
        "key_url": "https://dash.cloudflare.com/profile/api-tokens",
        "key_help": "https://free-llm.com/provider/cloudflare-workers-ai",
        "models": ["@cf/utter-project/eurollm-9b-it", "@cf/swiss-ai/apertus-v1.5-8b", "@cf/ibm-granite/granite-4.0-h-micro"],
        "limits": "10,000 neurons/day",
        "signup": "free account · no card",
        "note": "Replace {account_id} in the Base URL with your Cloudflare account ID.",
    },
    {
        "id": "kilo-gateway",
        "name": "Kilo AI Gateway",
        "base_url": "https://ai-gateway.kilo.ai/api/v1",
        "key_url": "https://ai-gateway.kilo.ai",
        "key_help": "https://free-llm.com/provider/kilo-gateway",
        "models": [
            "nvidia/nemotron-3.5-lightning:free",
            "nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free",
            "nvidia/nemotron-3.5-super-vl:free",
            "nvidia/nemotron-3-ultra-550b-a55b:free",
        ],
        "limits": "200 req/hour per IP",
        "signup": "free account or anonymous",
        "note": "Anonymous use is allowed on the free models.",
    },
    {
        "id": "pollinations",
        "name": "Pollinations.ai",
        "base_url": "https://gen.pollinations.ai/v1",
        "key_url": "https://free-llm.com/provider/pollinations-ai",
        "key_help": "https://free-llm.com/provider/pollinations-ai",
        "models": ["openai/gpt-oss-20b", "mistralai/mistral-large-3", "moonshotai/kimi-k2.6", "z-ai/glm-5.3-flash"],
        "limits": "Free usage paid from Quest Pollen earned in the dashboard",
        "signup": "free account · no card",
        "note": "API key is required now; anonymous access was removed.",
    },
    {
        "id": "vaaya",
        "name": "Vaaya",
        "base_url": "https://vaaya.ai/api/llm/v1",
        "key_url": "https://free-llm.com/provider/vaaya",
        "key_help": "https://free-llm.com/provider/vaaya",
        "models": ["vaaya/free", "openai/gpt-oss-120b:free", "google/gemma-4-26b-a4b-it:free", "openai/gpt-oss-20b:free"],
        "limits": "30 req/min · 200K tokens/day",
        "signup": "free account · no card",
        "note": "Token budget is shared across the free models.",
    },
    {
        "id": "ai-horde",
        "name": "AI Horde (OpenAI-compatible front)",
        "base_url": "https://oai.aihorde.net/v1",
        "key_url": "https://aihorde.net/register",
        "key_help": "https://free-llm.com/provider/ai-horde",
        "models": ["koboldcpp/Llama-3.2-1B-Instruct", "koboldcpp/L3-8B-Stheno-v3.2"],
        "limits": "Queue-based · no fixed cap",
        "signup": "no signup needed",
        "note": "Volunteer capacity — slow, but no key required.",
    },
    {
        "id": "aihubmix",
        "name": "AIHubMix (free models)",
        "base_url": "https://aihubmix.com/v1",
        "key_url": "https://free-llm.com/provider/aihubmix",
        "key_help": "https://free-llm.com/provider/aihubmix",
        "models": [],
        "limits": "5 req/min · 100 req/day · 1M tokens/day",
        "signup": "free account · no card",
        "note": "Free routes are the ones ending in -free; type the model id.",
    },
    {
        "id": "aethercomputee",
        "name": "AetherComputee",
        "base_url": "https://api.aethercomputee.com/v1",
        "key_url": "https://free-llm.com/provider/aethercomputee",
        "key_help": "https://free-llm.com/provider/aethercomputee",
        "models": ["deepseek-v4.1-flash", "glm-5.3-flash", "mimo-2.6-flash", "glm-5.4"],
        "limits": "5 req/min · 5M tokens/day",
        "signup": "free account · no card",
        "note": "Daily token allowance is claimed manually in the console.",
    },
    {
        "id": "custom",
        "name": "Custom (any OpenAI-compatible endpoint)",
        "base_url": "",
        "key_url": "",
        "key_help": "",
        "models": [],
        "limits": "",
        "signup": "",
        "note": "Type your own Base URL and Model below.",
    },
]


def catalog():
    """The catalog payload served at /api/providers."""
    return {
        "catalog_date": CATALOG_DATE,
        "source": "https://free-llm.com",
        "providers": PROVIDERS,
    }


# ---------------------------------------------------------------------------
# Full catalog, fetched live from free-llm.com (optional; needs network)
# ---------------------------------------------------------------------------

FULL_SOURCES = [
    "https://free-llm.com/catalog.json",
    "https://cdn.jsdelivr.net/gh/nejib1/Free-LLM@main/data/providers.json",
]


def _get_json(url, timeout=25):
    import json as _json
    from urllib import request as _req
    r = _req.Request(url, headers={"User-Agent": "VectorForge/1.4"})
    with _req.urlopen(r, timeout=timeout) as resp:
        return _json.loads(resp.read().decode("utf-8"))


def full_catalog():
    """Fetch the live free-llm.com catalog and normalise it for the app."""
    raw = None
    last = None
    for url in FULL_SOURCES:
        try:
            raw = _get_json(url)
            break
        except Exception as exc:  # try the next mirror
            last = exc
    if raw is None:
        raise RuntimeError("Could not fetch the free-llm.com catalog: %s" % last)

    out = []
    for p in raw.get("providers", []):
        if not p.get("openai_compatible"):
            continue
        base = (p.get("openai_base_url") or p.get("base_url") or "").strip()
        if not base:
            continue
        models = [m.get("id") for m in p.get("models", []) if m.get("kind") == "chat" and m.get("id")]
        out.append({
            "id": p.get("slug") or p.get("name", "").lower().replace(" ", "-"),
            "name": p.get("name") or p.get("slug") or "provider",
            "base_url": base,
            "key_url": p.get("key_help_url") or p.get("url") or "",
            "key_help": p.get("url") or "",
            "models": models,
            "limits": p.get("rate_limit") or p.get("daily_limit") or "",
            "signup": ", ".join(p.get("needs") or []) or p.get("signup_requirement") or "",
            "note": (p.get("free_tier") or "") + (" · " + (p.get("category") or "")),
        })
    out.sort(key=lambda x: (x["name"] or "").lower())
    return {
        "ok": True,
        "count": len(out),
        "catalog_date": raw.get("generated_at") or raw.get("updated_at") or "",
        "providers": out,
    }
