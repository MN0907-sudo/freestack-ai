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
