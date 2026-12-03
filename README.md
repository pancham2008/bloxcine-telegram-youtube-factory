# BloxTwist — On-Demand Roblox Cinematic Shorts Factory

![Cost](https://img.shields.io/badge/Cost-%E2%82%B90%20Free%20Stack-brightgreen)
![Python](https://img.shields.io/badge/Python-3.11-blue)
![Automation](https://img.shields.io/badge/GitHub%20Actions-Automated-2088FF)
![Channel](https://img.shields.io/badge/YouTube-@BloxTwistStories-FF0000)

> **On-Demand Telegram-Triggered ₹0 3D Roblox Cinematic Drama & Twist Shorts Studio**

Part of the **Master Empire CEO v6.0** autonomous multi-channel YouTube ecosystem — engineered to run **100% on ₹0 free-tier infrastructure** with zero manual video editing.

## Architecture & Pipeline

```text
Cloudflare Exact-Time Trigger (0s delay)
        │
        ▼
  1. Read CEO v6.0 Directives & 8-Niche Competitor Radar (config/ceo_directives.json)
        │
        ▼
  2. AI Script & Retention Engine (Gemini Primary → Groq Auto-Fallback)
        │
        ▼
  3. Audio & Visual Synthesis (Multi-Character Microsoft Edge-TTS (Automatic Character-to-Voice Mapping))
        │
        ▼
  4. Automated Video Assembly & Quality Check (1080p FFmpeg / Remotion)
        │
        ▼
  5. YouTube Data API v3 Upload + Telegram Preview + Auto-Memory Commit
```

## Key Features

- Send any story idea on Telegram → full 3D animated Short renders & uploads automatically
- Automatic expression, camera move, action & watermark mapper in `analyzer.py`
- 5× faster parallel frame rendering (`--fps 24 --workers 4 --scale 0.6667` + Lanczos upscale)
- Monetization-safe original storytelling with zero copyright audio/assets

## Technical Stack (₹0 Free Tier)

| Component | Implementation |
| --- | --- |
| **YouTube Channel** | `@BloxTwistStories` |
| **Schedule** | On-Demand via Telegram Bot (`BloxTales` → Cloudflare Worker `bloxcine-factory-bot`) |
| **Voice / Audio** | Multi-Character Microsoft Edge-TTS (Automatic Character-to-Voice Mapping) |
| **Visual Pipeline** | Glare-Free 3D Browser Engine (`engine.js` / `sets.js`) + 24fps 4-Worker Parallel Render + Lanczos 1080×1920 Upscale |
| **Compute** | GitHub Actions (`ubuntu-latest`) |
| **Orchestration** | Master Empire CEO v6.0 + Cloudflare Cron Watchdog |

## Required Repository Secrets

All credentials are stored strictly in **GitHub Actions Encrypted Secrets** (never committed to code):

| Secret Name | Purpose |
| --- | --- |
| `GEMINI_API_KEY / GROQ_API_KEY` | Scene & dialogue analyzer |
| `YOUTUBE_CLIENT_ID / SECRET / REFRESH_TOKEN` | YouTube Data API v3 OAuth 2.0 |
| `TELEGRAM_BOT_TOKEN / TELEGRAM_CHAT_ID` | On-demand trigger & delivery bot |

## Running Manually or Testing Locally

```bash
pip install -r requirements.txt
python -m unittest discover -s tests -v
python main.py --dry-run
```

To run on GitHub Actions without publishing, trigger **Actions → Run workflow** with `dry_run: true`.

## Security & Governance

- Zero hardcoded API keys, tokens, or credentials in repository history.
- Respects Master Empire CEO v6.0 **Emergency STOP** and **Zero-Cost ₹0 Guardrails**.
- Automated `git pull --rebase --autostash` prevents concurrent memory commit conflicts.

## License

MIT License — built for autonomous, zero-cost AI media engineering.
