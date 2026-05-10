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
