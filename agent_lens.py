"""
AgentLens — AI-Powered LLM Discovery (Terminal)
Run: python agentlens.py
Install: pip install duckduckgo-search requests
No API key needed — Ollama use hoga!
"""

import sys, json, re, requests
from duckduckgo_search import DDGS

OLLAMA = "http://localhost:11434"
N      = 5

# ── Helpers ──────────────────────────────────────────────────────
def line(char="-", n=60): print(char * n)

def ollama_running():
    try: return requests.get(f"{OLLAMA}/api/tags", timeout=3).status_code == 200
    except: return False

def ollama_models():
    try:
        data = requests.get(f"{OLLAMA}/api/tags", timeout=5).json()
        return [{"name"  : m.get("name","?"),
                 "params": m.get("details",{}).get("parameter_size","—"),
                 "size"  : round(m.get("size",0)/1024**3, 2),
                 "quant" : m.get("details",{}).get("quantization_level","—")}
                for m in data.get("models",[])]
    except: return []

def pick_best_model():
    """Installed Ollama models mein se best auto-select karo."""
    models = ollama_models()
    if not models: return None
    priority = ["llama3","qwen","mistral","gemma","phi","deepseek"]
    for pref in priority:
        for m in models:
            if pref in m["name"].lower():
                return m["name"]
    return models[0]["name"]

# ── Web Search ──────────────────────────────────────────────────
def search(query):
    try:
        with DDGS() as d:
            res = d.text(f"best LLM {query} agentic tool calling 2025", max_results=6)
            return "\n\n".join(f"{r['title']}: {r['body']}" for r in res)
    except Exception as e:
        return f"Search failed: {e}"

# ── Ollama Chat ──────────────────────────────────────────────────
PROMPT = f"""You are AgentLens. Recommend {N} best LLMs for agentic AI workflows.
Return ONLY a valid JSON array. No markdown, no explanation. Example format:
[{{"rank":1,"name":"GPT-4o","provider":"OpenAI","parameters":"Unknown",
"description":"Why it fits the workflow.",
"key_features":["tool calling","128K context","fast inference"],
"tool_calling":"Yes","cost_tier":"Paid API","context_window":"128K",
"suitability_score":9.5}}]
Rules: rank 1-{N}, mix cloud + open-source models, tailor to the exact workflow described."""

def recommend(query, context, model):
    user_msg = f'Workflow: "{query}"\nWeb context:\n{context}\nReturn JSON array only.'
    try:
        resp = requests.post(
            f"{OLLAMA}/api/chat",
            json={
                "model": model,
                "messages": [
                    {"role": "system", "content": PROMPT},
                    {"role": "user",   "content": user_msg}
                ],
                "stream": False,
            },
            timeout=120,
        )
        raw = resp.json()["message"]["content"]
        raw = re.sub(r"```(?:json)?", "", raw).strip().strip("`")
        return json.loads(raw)
    except Exception as e:
        return [{"error": str(e)}]

# ── Display ──────────────────────────────────────────────────────
def show_status(model):
    line("=")
    print("  SYSTEM STATUS")
    line("=")
    # print(f"  OpenAI    : Not used (no key needed)")
    print(f"  Ollama    : {'Running — using model: ' + model if model else 'NOT RUNNING!'}")
    print(f"  Web Search: DuckDuckGo (free)")
    line("=")
    print()

def show_cards(recs, query):
    if not recs: return
    if "error" in recs[0]:
        print(f"Error: {recs[0]['error']}"); return
    line("=")
    print(f"  TOP {len(recs)} LLMs FOR: {query[:50]}")
    line("=")
    for r in recs:
        line()
        print(f"  #{r.get('rank')}  {r.get('name')}  |  Score: {r.get('suitability_score')}/10")
        line()
        print(f"  Provider     : {r.get('provider','—')}")
        print(f"  Parameters   : {r.get('parameters','—')}")
        print(f"  Context      : {r.get('context_window','—')}")
        print(f"  Cost         : {r.get('cost_tier','—')}")
        print(f"  Tool Calling : {r.get('tool_calling','—')}")
        print(f"  Description  : {r.get('description','—')}")
        feats = r.get("key_features", [])
        if feats:
            print(f"  Key Features :")
            for f in feats: print(f"    - {f}")
    line("="); print()

def show_table(recs):
    if not recs or "error" in recs[0]: return
    line("=")
    print("  COMPARISON TABLE")
    line("=")
    print(f"  {'#':<3} {'Model':<22} {'Provider':<12} {'Params':<10} {'Tool Call':<10} {'Score'}")
    line()
    for r in recs:
        tool = "Yes" if str(r.get("tool_calling","")).lower().startswith("yes") else "No"
        print(f"  {r.get('rank','?'):<3} {r.get('name','—'):<22} {r.get('provider','—'):<12} {r.get('parameters','—'):<10} {tool:<10} {r.get('suitability_score','—')}")
    line("="); print()

def show_ollama_models():
    line("=")
    print("  LOCAL MODELS (OLLAMA)")
    line("=")
    models = ollama_models()
    if not models:
        print("  No models installed."); print(); return
    print(f"  {'Model':<30} {'Params':<10} {'Size(GB)':<10} {'Quant':<10} Cost")
    line()
    for m in models:
        print(f"  {m['name']:<30} {m['params']:<10} {str(m['size']):<10} {m['quant']:<10} FREE")
    print()

# ── Main ─────────────────────────────────────────────────────────
def main():
    line("=")
    print("  AgentLens — AI-Powered LLM Discovery")
    print("  Ollama + DuckDuckGo | SAI / NAVTTC / Corvit")
    line("="); print()

    if not ollama_running():
        print("ERROR: Ollama nahi chal raha! 'ollama serve' command chalao."); sys.exit(1)

    model = pick_best_model()
    if not model:
        print("ERROR: Koi Ollama model nahi mila. 'ollama pull llama3.2' chalao."); sys.exit(1)

    show_status(model)

    print("Examples:")
    print("  - marketing automation agent")
    print("  - coding assistant agent")
    print("  - customer support workflow")
    print()

    history = []
    while True:
        try: query = input("Workflow describe karo (quit = exit): ").strip()
        except (KeyboardInterrupt, EOFError): break

        if query.lower() in ("quit","exit","q"): break
        if not query: print("Kuch toh likho!"); continue

        history.append(query)

        print(f"Searching web...")
        ctx = search(query)

        print(f"Getting recommendations from {model}...")
        recs = recommend(query, ctx, model)
        print()

        show_cards(recs, query)
        show_table(recs)
        show_ollama_models()

        if len(history) > 1:
            print(f"Session: {len(history)} queries total")

    print("\nKhuda Hafiz!\n")

if __name__ == "__main__":
    main()  