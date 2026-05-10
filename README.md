# FreeStack AI Freelancer Engine
> Zero-cost multi-AI automation for freelance work on Fiverr/Upwork.
> Combines Gemini + Groq + OpenRouter + Ollama locally.

## What It Does
- Generates full WordPress sites & plugins from a brief
- Builds YouTube channel strategy + scripts + content calendar
- Writes SEO articles, social posts, email campaigns
- Builds Micro-SaaS / web apps with deployment instructions
- Writes winning Fiverr proposals

## Requirements
- Fedora or Ubuntu Linux
- 8GB+ RAM (16GB recommended, no GPU needed)
- Internet connection for free API keys

## Install & Run (3 steps)

```bash
git clone https://github.com/MN0907-sudo/freestack-ai.git
cd freestack-ai
cp .env.example .env
nano .env
chmod +x setup.sh
./setup.sh
./start.sh
```

## Free API Keys (all $0, no credit card)
| Service | URL |
|---|---|
| Gemini | https://aistudio.google.com/app/apikey |
| Groq | https://console.groq.com/keys |
| OpenRouter | https://openrouter.ai/keys |

## Usage
After `./start.sh` open **http://localhost:8000**
A public HTTPS URL (Cloudflare) will be printed for phone/remote access.

## Stop / Status
```bash
./stop.sh
./status.sh
```

## Built by
[MN0907-sudo](https://github.com/MN0907-sudo)
