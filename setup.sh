#!/bin/bash
# ================================================================
#  FreeStack AI Freelancer Engine — Fedora Setup Script
#  Dell Latitude 5401 · Fedora Linux · $0/month
# ================================================================
set -e

GREEN='\033[0;32m'; BLUE='\033[0;34m'; YELLOW='\033[1;33m'; RED='\033[0;31m'; NC='\033[0m'
step()  { echo -e "\n${BLUE}▸ $1${NC}"; }
ok()    { echo -e "${GREEN}✓ $1${NC}"; }
warn()  { echo -e "${YELLOW}⚠ $1${NC}"; }

echo ""
echo "╔══════════════════════════════════════════════════╗"
echo "║   FreeStack AI Freelancer Engine — Setup         ║"
echo "║   Fedora · Dell Latitude 5401 · Cost: \$0/month   ║"
echo "╚══════════════════════════════════════════════════╝"
echo ""

PROJECT_DIR="$HOME/freestack"
mkdir -p "$PROJECT_DIR/logs"
mkdir -p "$PROJECT_DIR/outputs"
cd "$PROJECT_DIR"

# ── Step 1: System packages ──────────────────────────────────
step "Updating system and installing dependencies..."
sudo dnf update -y -q
sudo dnf install -y -q curl wget git unzip zip python3 python3-pip gcc gcc-c++ make procps-ng
ok "System dependencies ready"

# ── Step 2: Node.js 20 LTS ───────────────────────────────────
step "Installing Node.js 20 LTS..."
if ! command -v node &>/dev/null || [[ "$(node -v 2>/dev/null)" < "v20" ]]; then
    curl -fsSL https://rpm.nodesource.com/setup_20.x | sudo bash - > /dev/null 2>&1
    sudo dnf install -y -q nodejs
fi
ok "Node.js $(node --version) installed"

# ── Step 3: n8n ──────────────────────────────────────────────
step "Installing n8n (visual workflow automation)..."
if ! command -v n8n &>/dev/null; then
    sudo npm install -g n8n --quiet 2>/dev/null
fi
ok "n8n installed"

# ── Step 4: Python virtual environment ───────────────────────
step "Setting up Python virtual environment..."
python3 -m venv venv
source venv/bin/activate
pip install --quiet --upgrade pip

step "Installing Python packages..."
pip install --quiet fastapi "uvicorn[standard]" python-dotenv httpx aiofiles python-multipart
ok "Python packages installed"
deactivate

# ── Step 5: Ollama ───────────────────────────────────────────
step "Installing Ollama (local AI inference)..."
if ! command -v ollama &>/dev/null; then
    curl -fsSL https://ollama.com/install.sh | sh > /dev/null 2>&1
fi
ok "Ollama installed"

step "Starting Ollama temporarily to pull model..."
ollama serve > /tmp/ollama_setup.log 2>&1 &
OLLAMA_PID=$!
sleep 3

step "Pulling phi4-mini model (~2.5 GB, CPU-friendly)..."
warn "May take 5–15 min depending on your internet speed..."
ollama pull phi4-mini
ok "phi4-mini model downloaded"
kill $OLLAMA_PID 2>/dev/null || true; sleep 1

# ── Step 6: Cloudflare Tunnel ────────────────────────────────
step "Installing cloudflared (Cloudflare Tunnel)..."
if ! command -v cloudflared &>/dev/null; then
    wget -q "https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-x86_64.rpm" -O /tmp/cloudflared.rpm
    sudo rpm -ivh /tmp/cloudflared.rpm > /dev/null 2>&1
    rm /tmp/cloudflared.rpm
fi
ok "cloudflared $(cloudflared --version) installed"

# ── Step 7: .env file ────────────────────────────────────────
step "Creating .env configuration file..."
if [ ! -f .env ]; then
cat > .env << 'ENVEOF'
# ================================================
#  FreeStack AI — Environment Configuration
# ================================================

# Google AI Studio (FREE): https://aistudio.google.com/app/apikey
GEMINI_API_KEY=your_gemini_key_here

# Groq Console (FREE): https://console.groq.com/keys
GROQ_API_KEY=your_groq_key_here

# OpenRouter (FREE): https://openrouter.ai/keys
OPENROUTER_API_KEY=your_openrouter_key_here

APP_PORT=8000
N8N_PORT=5678
ENVEOF
fi
ok ".env created"

# ── Step 8: start / stop / status scripts ────────────────────
step "Creating start/stop/status scripts..."

cat > start.sh << 'STARTEOF'
#!/bin/bash
PROJECT_DIR="$HOME/freestack"
cd "$PROJECT_DIR"
source venv/bin/activate

echo ""
echo "╔══════════════════════════════════════╗"
echo "║  Starting FreeStack AI Engine...     ║"
echo "╚══════════════════════════════════════╝"
echo ""

pkill -f "ollama serve" 2>/dev/null || true
pkill -f "n8n start"    2>/dev/null || true
pkill -f "uvicorn app"  2>/dev/null || true
pkill -f "cloudflared"  2>/dev/null || true
sleep 1

ollama serve                                    > "$PROJECT_DIR/logs/ollama.log" 2>&1 &
echo "  [1/5] Ollama        → localhost:11434"

N8N_PORT=5678 n8n start                        > "$PROJECT_DIR/logs/n8n.log" 2>&1 &
echo "  [2/5] n8n Workflows → localhost:5678"

uvicorn app:app --host 0.0.0.0 --port 8000     > "$PROJECT_DIR/logs/app.log" 2>&1 &
echo "  [3/5] Main App      → localhost:8000"

sleep 4

cloudflared tunnel --url http://localhost:8000 > "$PROJECT_DIR/logs/tunnel_app.log" 2>&1 &
echo "  [4/5] App public tunnel  → generating..."

cloudflared tunnel --url http://localhost:5678 > "$PROJECT_DIR/logs/tunnel_n8n.log" 2>&1 &
echo "  [5/5] n8n public tunnel  → generating..."

echo ""
echo "  Waiting 20s for Cloudflare tunnels..."
sleep 20

APP_URL=$(grep -o 'https://[a-z0-9-]*\.trycloudflare\.com' "$PROJECT_DIR/logs/tunnel_app.log" 2>/dev/null | head -1)
N8N_URL=$(grep -o 'https://[a-z0-9-]*\.trycloudflare\.com' "$PROJECT_DIR/logs/tunnel_n8n.log" 2>/dev/null | head -1)

echo ""
echo "╔══════════════════════════════════════════════════════╗"
echo "║  FreeStack AI is LIVE! ✓                             ║"
echo "╠══════════════════════════════════════════════════════╣"
echo "║  LOCAL:                                              ║"
echo "║    App : http://localhost:8000                       ║"
echo "║    n8n : http://localhost:5678                       ║"
echo "║                                                      ║"
echo "║  PUBLIC (open on phone/anywhere):                    ║"
[ -n "$APP_URL" ] && printf "║    App : %-43s║\n" "$APP_URL" || echo "║    App : check logs/tunnel_app.log                   ║"
[ -n "$N8N_URL" ] && printf "║    n8n : %-43s║\n" "$N8N_URL" || echo "║    n8n : check logs/tunnel_n8n.log                   ║"
echo "║                                                      ║"
echo "║  To stop: ./stop.sh  |  Status: ./status.sh          ║"
echo "╚══════════════════════════════════════════════════════╝"
echo ""
STARTEOF

cat > stop.sh << 'STOPEOF'
#!/bin/bash
echo "Stopping FreeStack AI..."
pkill -f "ollama serve" 2>/dev/null && echo "  ✓ Ollama stopped"    || true
pkill -f "n8n start"    2>/dev/null && echo "  ✓ n8n stopped"       || true
pkill -f "uvicorn app"  2>/dev/null && echo "  ✓ Main app stopped"  || true
pkill -f "cloudflared"  2>/dev/null && echo "  ✓ Tunnels stopped"   || true
echo "Done."
STOPEOF

cat > status.sh << 'STATUSEOF'
#!/bin/bash
echo ""
echo "═══ FreeStack AI Status ═══"
pgrep -f "ollama serve" > /dev/null && echo "  ✓ Ollama     RUNNING" || echo "  ✗ Ollama     STOPPED"
pgrep -f "n8n start"    > /dev/null && echo "  ✓ n8n        RUNNING" || echo "  ✗ n8n        STOPPED"
pgrep -f "uvicorn app"  > /dev/null && echo "  ✓ Main App   RUNNING" || echo "  ✗ Main App   STOPPED"
pgrep -f "cloudflared"  > /dev/null && echo "  ✓ Tunnels    RUNNING" || echo "  ✗ Tunnels    STOPPED"
echo ""
APP_URL=$(grep -o 'https://[a-z0-9-]*\.trycloudflare\.com' "$HOME/freestack/logs/tunnel_app.log" 2>/dev/null | head -1)
N8N_URL=$(grep -o 'https://[a-z0-9-]*\.trycloudflare\.com' "$HOME/freestack/logs/tunnel_n8n.log" 2>/dev/null | head -1)
[ -n "$APP_URL" ] && echo "  App URL : $APP_URL"
[ -n "$N8N_URL" ] && echo "  n8n URL : $N8N_URL"
echo ""
STATUSEOF

chmod +x start.sh stop.sh status.sh
ok "start.sh / stop.sh / status.sh created"

echo ""
echo "╔══════════════════════════════════════════════════════╗"
echo "║  SETUP COMPLETE! 🎉                                  ║"
echo "╠══════════════════════════════════════════════════════╣"
echo "║                                                      ║"
echo "║  NEXT STEPS:                                         ║"
echo "║                                                      ║"
echo "║  1. Copy app.py into ~/freestack/                    ║"
echo "║                                                      ║"
echo "║  2. Add your FREE API keys:                          ║"
echo "║       nano ~/freestack/.env                          ║"
echo "║                                                      ║"
echo "║     Gemini  → aistudio.google.com/app/apikey         ║"
echo "║     Groq    → console.groq.com/keys                  ║"
echo "║     OpenRtr → openrouter.ai/keys                     ║"
echo "║                                                      ║"
echo "║  3. Launch:                                          ║"
echo "║       cd ~/freestack && ./start.sh                   ║"
echo "║                                                      ║"
echo "╚══════════════════════════════════════════════════════╝"
echo ""
