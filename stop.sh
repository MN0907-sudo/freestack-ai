#!/bin/bash
echo "Stopping FreeStack AI..."
pkill -f "ollama serve" 2>/dev/null && echo "  ✓ Ollama stopped"    || true
pkill -f "n8n start"    2>/dev/null && echo "  ✓ n8n stopped"       || true
pkill -f "uvicorn app"  2>/dev/null && echo "  ✓ Main app stopped"  || true
pkill -f "cloudflared"  2>/dev/null && echo "  ✓ Tunnels stopped"   || true
echo "Done."
