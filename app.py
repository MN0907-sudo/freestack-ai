"""
FreeStack AI Freelancer Engine — Main Application
FastAPI backend + embedded web UI
"""

from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse
from dotenv import load_dotenv
import httpx
import os
import json
import time

load_dotenv()

app = FastAPI(title="FreeStack AI")

# ── API Keys from .env ────────────────────────────────────────
GEMINI_KEY      = os.getenv("GEMINI_API_KEY", "")
GROQ_KEY        = os.getenv("GROQ_API_KEY", "")
OPENROUTER_KEY  = os.getenv("OPENROUTER_API_KEY", "")

# ── Pipeline Definitions ──────────────────────────────────────
PIPELINES = {
    "wordpress": {
        "name": "WordPress / Full-Stack Dev",
        "icon": "🌐",
        "placeholder": "e.g. Build me a WordPress real estate listing plugin with search filters, property cards, Google Maps, and a contact form. Must be mobile-friendly.",
        "system": """You are an expert WordPress and full-stack web developer with 10+ years experience.
When given a client brief, produce a COMPLETE, production-ready deliverable:

1. **Project Overview** — Architecture summary
2. **File Structure** — Full directory tree
3. **Core Code Files** — Write ALL PHP, CSS, JS files completely (no placeholders)
4. **Database Schema** — SQL if needed
5. **Setup Instructions** — Step-by-step install guide
6. **Fiverr Delivery Message** — Professional message to send client

Be thorough. Write real, working code. No lorem ipsum, no TODO comments."""
    },
    "youtube": {
        "name": "YouTube Channel Builder",
        "icon": "▶",
        "placeholder": "e.g. I want to start a YouTube channel about personal finance for Gen Z in Pakistan. Help me build it from scratch.",
        "system": """You are a top YouTube growth strategist with experience building 100k+ subscriber channels.
When given a channel concept or niche, produce:

1. **Channel Identity** — Name options, tagline, positioning
2. **30-Video Content Calendar** — Titles, formats, thumbnail concepts
3. **First 3 Video Scripts** — Full scripts with hook, content, CTA, B-roll notes
4. **SEO Strategy** — Primary keywords, tags, description templates
5. **Monetization Roadmap** — AdSense timeline, sponsorship angles, digital products
6. **Upload Schedule** — Optimal posting times for the niche

Be specific, actionable, and algorithm-aware."""
    },
    "content": {
        "name": "SEO Content / Copywriting",
        "icon": "✍",
        "placeholder": "e.g. Write a complete SEO article about 'best laptops for students in Pakistan under 80000 rupees' targeting Google Pakistan.",
        "system": """You are an expert SEO content writer and conversion copywriter.
When given a topic or brief, produce:

1. **SEO Article** — 1800-2500 words, properly structured with H2/H3 headers
2. **Meta Title** — Under 60 chars, keyword-optimized
3. **Meta Description** — Under 160 chars, compelling
4. **10 Social Media Posts** — Twitter/X, LinkedIn, Instagram captions
5. **Email Newsletter Version** — Condensed 300-word version
6. **Internal Linking Suggestions** — 5 related topic ideas

Write naturally, avoid AI-sounding phrases. Optimize for E-E-A-T."""
    },
    "saas": {
        "name": "Micro-SaaS / Web App",
        "icon": "⚙",
        "placeholder": "e.g. Build a simple invoice generator web app. User enters client name, items, prices. Generates a PDF invoice. Deploy on Vercel free.",
        "system": """You are a senior full-stack developer specializing in modern web applications.
When given an app idea or requirements, produce:

1. **Architecture Plan** — Tech stack, component diagram
2. **Frontend Code** — Complete React/Next.js or vanilla HTML/CSS/JS
3. **Backend Code** — Node.js/FastAPI routes, business logic
4. **Database Schema** — SQL or NoSQL structure
5. **API Documentation** — All endpoints documented
6. **Deploy Guide** — Step-by-step for Vercel/Netlify free tier

Write complete, copy-paste-ready code. Include all imports and config files."""
    },
    "proposal": {
        "name": "Fiverr Proposal Writer",
        "icon": "📋",
        "placeholder": "e.g. Paste a Fiverr job description here and I'll write a winning proposal that gets responses.",
        "system": """You are a top-rated Fiverr seller with 5 years experience writing proposals that convert.
When given a job posting, produce:

1. **Winning Proposal** — Personalized, concise, addresses their exact needs
2. **Questions to Ask** — 2-3 smart clarifying questions that show expertise
3. **Your Pitch** — Why you're the right person
4. **Timeline & Pricing** — Realistic estimates
5. **Portfolio Line** — How to mention past work naturally

Keep it under 200 words. Be direct. Don't start with 'Hi, I am...'"""
    },
}

# ── AI Provider Functions ─────────────────────────────────────
async def call_groq(prompt: str, system: str) -> str:
    async with httpx.AsyncClient(timeout=90) as client:
        r = await client.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers={"Authorization": f"Bearer {GROQ_KEY}"},
            json={
                "model": "llama-3.3-70b-versatile",
                "messages": [
                    {"role": "system", "content": system},
                    {"role": "user", "content": prompt}
                ],
                "max_tokens": 4096,
                "temperature": 0.7,
            }
        )
        r.raise_for_status()
        return r.json()["choices"][0]["message"]["content"]


async def call_gemini(prompt: str, system: str) -> str:
    async with httpx.AsyncClient(timeout=120) as client:
        r = await client.post(
            f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={GEMINI_KEY}",
            json={
                "system_instruction": {"parts": [{"text": system}]},
                "contents": [{"parts": [{"text": prompt}]}],
                "generationConfig": {"maxOutputTokens": 8192, "temperature": 0.7},
            }
        )
        r.raise_for_status()
        return r.json()["candidates"][0]["content"]["parts"][0]["text"]


async def call_openrouter(prompt: str, system: str) -> str:
    async with httpx.AsyncClient(timeout=120) as client:
        r = await client.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {OPENROUTER_KEY}",
                "HTTP-Referer": "https://freestack.local",
                "X-Title": "FreeStack AI",
            },
            json={
                "model": "deepseek/deepseek-r1:free",
                "messages": [
                    {"role": "system", "content": system},
                    {"role": "user", "content": prompt}
                ],
                "max_tokens": 4096,
            }
        )
        r.raise_for_status()
        return r.json()["choices"][0]["message"]["content"]


async def call_ollama(prompt: str, system: str) -> str:
    async with httpx.AsyncClient(timeout=600) as client:
        r = await client.post(
            "http://localhost:11434/api/chat",
            json={
                "model": "phi4-mini",
                "messages": [
                    {"role": "system", "content": system},
                    {"role": "user", "content": prompt}
                ],
                "stream": False,
            }
        )
        r.raise_for_status()
        return r.json()["message"]["content"]


async def smart_generate(prompt: str, system: str) -> dict:
    """
    Smart fallback orchestrator.
    Tries: Groq → Gemini → OpenRouter → Ollama (local)
    """
    providers = []
    if GROQ_KEY and GROQ_KEY != "your_groq_key_here":
        providers.append(("Groq (Llama 3.3 70B)", call_groq))
    if GEMINI_KEY and GEMINI_KEY != "your_gemini_key_here":
        providers.append(("Gemini 2.0 Flash", call_gemini))
    if OPENROUTER_KEY and OPENROUTER_KEY != "your_openrouter_key_here":
        providers.append(("OpenRouter / DeepSeek R1", call_openrouter))
    providers.append(("Ollama phi4-mini (local)", call_ollama))  # always available

    for name, fn in providers:
        try:
            start = time.time()
            result = await fn(prompt, system)
            elapsed = round(time.time() - start, 1)
            return {"output": result, "provider": name, "time": elapsed, "success": True}
        except Exception as e:
            print(f"[{name}] failed: {type(e).__name__}: {e}")
            continue

    return {
        "output": "⚠ All AI providers failed. Please check your API keys in the .env file.",
        "provider": "none",
        "time": 0,
        "success": False,
    }


# ── Routes ────────────────────────────────────────────────────
@app.get("/", response_class=HTMLResponse)
async def home():
    return HTML_UI

@app.post("/generate")
async def generate(request: Request):
    body = await request.json()
    pipeline_id = body.get("pipeline", "wordpress")
    prompt = body.get("prompt", "").strip()

    if not prompt:
        raise HTTPException(status_code=400, detail="Prompt is required")

    pipeline = PIPELINES.get(pipeline_id, PIPELINES["wordpress"])
    result = await smart_generate(prompt, pipeline["system"])
    result["pipeline_name"] = pipeline["name"]
    return result

@app.get("/pipelines")
async def get_pipelines():
    return {k: {"name": v["name"], "icon": v["icon"], "placeholder": v["placeholder"]}
            for k, v in PIPELINES.items()}

@app.get("/health")
async def health():
    keys = {
        "gemini": bool(GEMINI_KEY and GEMINI_KEY != "your_gemini_key_here"),
        "groq": bool(GROQ_KEY and GROQ_KEY != "your_groq_key_here"),
        "openrouter": bool(OPENROUTER_KEY and OPENROUTER_KEY != "your_openrouter_key_here"),
        "ollama": True,
    }
    return {"status": "running", "api_keys_configured": keys}


# ── Embedded HTML UI ─────────────────────────────────────────
HTML_UI = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>FreeStack AI</title>
<style>
  @import url('https://fonts.googleapis.com/css2?family=Space+Mono:wght@400;700&family=Syne:wght@700;800&display=swap');
  *{box-sizing:border-box;margin:0;padding:0}
  :root{--bg:#070710;--surface:#0d0d1a;--border:#1a1a2e;--text:#e2e8f0;--muted:#475569;--blue:#3b82f6;--green:#10b981;--orange:#f59e0b;--red:#ef4444;--purple:#8b5cf6}
  body{background:var(--bg);color:var(--text);font-family:'Space Mono',monospace;min-height:100vh}
  header{background:var(--surface);border-bottom:1px solid var(--border);padding:16px 24px;display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap}
  .logo{font-family:'Syne',sans-serif;font-weight:800;font-size:22px;color:#fff}
  .logo span{color:var(--blue)}
  .status-dot{width:8px;height:8px;border-radius:50%;background:var(--green);box-shadow:0 0 8px var(--green);animation:pulse 2s infinite}
  @keyframes pulse{0%,100%{opacity:1}50%{opacity:.4}}
  .status-bar{display:flex;align-items:center;gap:8px;font-size:11px;color:var(--muted)}
  main{max-width:920px;margin:0 auto;padding:24px 16px}
  .pipelines{display:flex;gap:8px;margin-bottom:20px;flex-wrap:wrap}
  .pipe-btn{padding:8px 14px;border-radius:8px;border:1px solid var(--border);background:var(--surface);color:var(--muted);font-size:11px;font-family:'Space Mono',monospace;font-weight:700;cursor:pointer;transition:all .2s;letter-spacing:.04em}
  .pipe-btn:hover{border-color:#2a2a4a;color:var(--text)}
  .pipe-btn.active{border-color:var(--blue);background:#0f172a;color:#fff}
  .input-area{background:var(--surface);border:1px solid var(--border);border-radius:12px;padding:20px;margin-bottom:16px}
  .input-label{font-size:11px;color:var(--blue);font-weight:700;letter-spacing:.1em;margin-bottom:10px}
  textarea{width:100%;background:#07070f;border:1px solid var(--border);border-radius:8px;padding:14px;color:var(--text);font-family:'Space Mono',monospace;font-size:13px;resize:vertical;min-height:120px;outline:none;line-height:1.6;transition:border .2s}
  textarea:focus{border-color:var(--blue)}
  .btn-row{display:flex;gap:10px;align-items:center;margin-top:12px;flex-wrap:wrap}
  .btn{padding:10px 22px;border-radius:8px;border:none;font-family:'Space Mono',monospace;font-weight:700;font-size:12px;cursor:pointer;transition:all .2s;letter-spacing:.05em}
  .btn-primary{background:var(--blue);color:#fff}
  .btn-primary:hover{background:#2563eb}
  .btn-primary:disabled{background:#1e3a5f;color:#475569;cursor:not-allowed}
  .btn-clear{background:transparent;color:var(--muted);border:1px solid var(--border)}
  .btn-clear:hover{color:var(--text);border-color:#2a2a4a}
  .provider-badge{font-size:10px;color:var(--muted);padding:4px 8px;border:1px solid var(--border);border-radius:4px}
  .output-area{background:var(--surface);border:1px solid var(--border);border-radius:12px;overflow:hidden;display:none}
  .output-area.visible{display:block}
  .output-header{padding:12px 20px;border-bottom:1px solid var(--border);display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap}
  .output-meta{display:flex;gap:10px;align-items:center;flex-wrap:wrap}
  .badge{padding:3px 8px;border-radius:4px;font-size:10px;font-weight:700;letter-spacing:.06em}
  .badge-green{background:#10b98122;color:var(--green)}
  .badge-blue{background:#3b82f622;color:var(--blue)}
  .badge-orange{background:#f59e0b22;color:var(--orange)}
  .copy-btn{padding:6px 12px;border-radius:6px;border:1px solid var(--border);background:transparent;color:var(--muted);font-size:11px;font-family:'Space Mono',monospace;cursor:pointer;transition:all .2s}
  .copy-btn:hover{color:var(--text);border-color:#2a2a4a}
  .output-content{padding:20px;font-size:13px;line-height:1.8;white-space:pre-wrap;word-break:break-word;max-height:70vh;overflow-y:auto;color:#c8d3e0}
  .output-content::-webkit-scrollbar{width:4px}.output-content::-webkit-scrollbar-track{background:#0a0a14}.output-content::-webkit-scrollbar-thumb{background:#1e2035;border-radius:2px}
  .loading{display:none;padding:24px;text-align:center;color:var(--muted);font-size:12px}
  .loading.visible{display:block}
  .spinner{display:inline-block;width:20px;height:20px;border:2px solid var(--border);border-top-color:var(--blue);border-radius:50%;animation:spin .8s linear infinite;margin-bottom:10px}
  @keyframes spin{to{transform:rotate(360deg)}}
  .tips{font-size:11px;color:var(--muted);line-height:1.7;margin-top:16px;padding:14px 16px;background:var(--surface);border:1px solid var(--border);border-radius:8px;border-left:3px solid var(--purple)}
  .footer{text-align:center;padding:20px;font-size:10px;color:#1e1e2e;margin-top:20px}
  .keys-warning{background:#f59e0b11;border:1px solid #f59e0b44;border-radius:8px;padding:12px 16px;margin-bottom:16px;font-size:12px;color:var(--orange);display:none}
  .keys-warning.show{display:block}
  @media(max-width:600px){header{padding:12px}.logo{font-size:18px}main{padding:16px 12px}.pipe-btn{font-size:10px;padding:7px 10px}}
</style>
</head>
<body>
<header>
  <div class="logo">Free<span>Stack</span> AI</div>
  <div class="status-bar">
    <div class="status-dot" id="dot"></div>
    <span id="status-text">checking...</span>
  </div>
</header>

<main>
  <div class="keys-warning" id="keys-warn">
    ⚠ Some API keys are not configured. Add them to your <code>.env</code> file and restart.
    The system will fall back to Ollama (local, slower) for unconfigured providers.
  </div>

  <div class="pipelines" id="pipeline-list">
    <!-- populated by JS -->
  </div>

  <div class="input-area">
    <div class="input-label" id="pipeline-label">WORDPRESS / FULL-STACK DEV</div>
    <textarea id="prompt" placeholder="Loading..."></textarea>
    <div class="btn-row">
      <button class="btn btn-primary" id="gen-btn" onclick="generate()">▶ GENERATE</button>
      <button class="btn btn-clear" onclick="clearAll()">CLEAR</button>
      <span class="provider-badge" id="provider-hint">Will try: Groq → Gemini → OpenRouter → Ollama</span>
    </div>
  </div>

  <div class="loading" id="loading">
    <div class="spinner"></div>
    <div id="loading-text">Generating with AI...</div>
  </div>

  <div class="output-area" id="output-area">
    <div class="output-header">
      <div class="output-meta">
        <span class="badge badge-green" id="out-pipeline">WordPress Dev</span>
        <span class="badge badge-blue" id="out-provider">Groq</span>
        <span class="badge badge-orange" id="out-time">0s</span>
      </div>
      <button class="copy-btn" onclick="copyOutput()">COPY ALL</button>
    </div>
    <div class="output-content" id="output-content"></div>
  </div>

  <div class="tips" id="tips-box">
    💡 <strong>Tip:</strong> Be specific in your prompts — include tech stack, features, target audience, budget range. The more detail you give, the better the output.
  </div>
</main>

<div class="footer">FREESTACK AI · $0/MONTH · RUNNING ON YOUR DELL LATITUDE 5401</div>

<script>
let activePipeline = 'wordpress';
let pipelines = {};

async function loadPipelines() {
  try {
    const r = await fetch('/pipelines');
    pipelines = await r.json();
    const container = document.getElementById('pipeline-list');
    container.innerHTML = '';
    Object.entries(pipelines).forEach(([id, p], i) => {
      const btn = document.createElement('button');
      btn.className = 'pipe-btn' + (id === activePipeline ? ' active' : '');
      btn.textContent = p.icon + ' ' + p.name;
      btn.onclick = () => selectPipeline(id, btn);
      container.appendChild(btn);
    });
    selectPipeline('wordpress', document.querySelector('.pipe-btn.active'));
  } catch(e) { console.error(e); }
}

function selectPipeline(id, btn) {
  activePipeline = id;
  document.querySelectorAll('.pipe-btn').forEach(b => b.classList.remove('active'));
  if(btn) btn.classList.add('active');
  const p = pipelines[id];
  if(p) {
    document.getElementById('pipeline-label').textContent = p.name.toUpperCase();
    document.getElementById('prompt').placeholder = p.placeholder;
  }
}

async function checkHealth() {
  try {
    const r = await fetch('/health');
    const data = await r.json();
    const keys = data.api_keys_configured;
    const allGood = keys.gemini && keys.groq;
    document.getElementById('dot').style.background = allGood ? '#10b981' : '#f59e0b';
    document.getElementById('dot').style.boxShadow = allGood ? '0 0 8px #10b981' : '0 0 8px #f59e0b';
    document.getElementById('status-text').textContent = allGood ? 'All systems online' : 'Partial — check .env keys';
    if(!allGood) document.getElementById('keys-warn').classList.add('show');
  } catch(e) {
    document.getElementById('dot').style.background = '#ef4444';
    document.getElementById('status-text').textContent = 'Server offline';
  }
}

async function generate() {
  const prompt = document.getElementById('prompt').value.trim();
  if (!prompt) { document.getElementById('prompt').focus(); return; }

  const btn = document.getElementById('gen-btn');
  btn.disabled = true;
  btn.textContent = '⏳ GENERATING...';
  document.getElementById('loading').classList.add('visible');
  document.getElementById('output-area').classList.remove('visible');
  document.getElementById('tips-box').style.display = 'none';

  const msgs = [
    'Routing to fastest AI provider...',
    'Generating your deliverable...',
    'Processing with AI...',
    'Almost done...'
  ];
  let mi = 0;
  const interval = setInterval(() => {
    document.getElementById('loading-text').textContent = msgs[mi % msgs.length];
    mi++;
  }, 3000);

  try {
    const r = await fetch('/generate', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({pipeline: activePipeline, prompt})
    });
    const data = await r.json();
    clearInterval(interval);

    document.getElementById('output-content').textContent = data.output;
    document.getElementById('out-pipeline').textContent = data.pipeline_name || activePipeline;
    document.getElementById('out-provider').textContent = '⚡ ' + (data.provider || 'AI');
    document.getElementById('out-time').textContent = (data.time || '?') + 's';
    document.getElementById('output-area').classList.add('visible');
    document.getElementById('output-area').scrollIntoView({behavior: 'smooth', block: 'start'});
  } catch(e) {
    clearInterval(interval);
    document.getElementById('output-content').textContent = 'Error: ' + e.message;
    document.getElementById('output-area').classList.add('visible');
  }

  document.getElementById('loading').classList.remove('visible');
  btn.disabled = false;
  btn.textContent = '▶ GENERATE';
  document.getElementById('tips-box').style.display = 'block';
}

function clearAll() {
  document.getElementById('prompt').value = '';
  document.getElementById('output-area').classList.remove('visible');
  document.getElementById('prompt').focus();
}

function copyOutput() {
  const text = document.getElementById('output-content').textContent;
  navigator.clipboard.writeText(text).then(() => {
    const btn = document.querySelector('.copy-btn');
    btn.textContent = 'COPIED ✓';
    setTimeout(() => btn.textContent = 'COPY ALL', 2000);
  });
}

document.getElementById('prompt').addEventListener('keydown', e => {
  if (e.ctrlKey && e.key === 'Enter') generate();
});

loadPipelines();
checkHealth();
</script>
</body>
</html>"""


if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("APP_PORT", 8000))
    uvicorn.run("app:app", host="0.0.0.0", port=port, reload=True)
