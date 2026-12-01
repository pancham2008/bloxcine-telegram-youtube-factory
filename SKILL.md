---
name: bloxcine-pro-studio-v4
description: BloxCine Pro Studio v4.1 (Complete Master Edition) — 1080x1920 Full HD Monetization-Safe 3D Blocky Storytelling Engine with 9 Content Creator Skills, Kallaway Storytelling, Phase 2 Retention Mechanics, Voiceover Storytelling Psychology, 2026 Shorts Search SEO, and 5-Question ("All 5 = NO") Monetization Auditor.
---

# BloxCine Pro Studio v4.1 — Complete Master Edition

An all-in-one, monetization-safe, copyright-safe 1080×1920 Full HD 3D blocky storytelling studio combining upgraded Three.js visuals, 42 original procedural SFX, and your complete **Creator Growth & Retention Ruleset**.

## Integrated Creator Skills (Built Into Code & Playbook)
1. **9 Content Creator Skills + Kallaway Short-Form Storytelling** (`references/story-formula.md`, `scripts/analyzer.py`):
   - Four S's Hook (0–2.5s) → Lock-In Zone → Body Block 1 → ~20s Mid-Video Rehook → Body Block 2 → Direct 1-Line CTA / Seamless Loop.
2. **Phase 2 Retention Mechanics & 2026 Shorts Search SEO** (`scripts/analyzer.py`, `scripts/bs.py`):
   - Enforces the **3-Second Visual Punch-In Rule** (auto-adds dynamic camera `push` on static shots > 3.0s with `--fix`).
   - Checks Ticking Clock, Chekhov's Gun + Echo Beginning at End (Seamless Loop), and generates `build/shorts_seo_pack.txt` (SEO title, bonus-fact description, Auto First-Comment, Anti-Clickbait Guard).
3. **Voiceover Storytelling Psychology** (`scripts/bs.py script`):
   - Exports `build/vo_script_psychology.txt` with beat-by-beat prosody & pacing cues (`[HOOK]`, `[LOCK-IN]`, `[TENSION]`, `[REHOOK]`, `[CLIMAX]`, `[PAYOFF / LOOP]`).
4. **5-Question Monetization-Safe ("All 5 = NO") Audit** (`scripts/analyzer.py`):
   - Explicitly grades Q1–Q5 (`NO (SAFE)` vs `YES (RISK)`) and supports `--history <projects_dir>` to ensure your last 20 videos never repeat identical layouts, sets, moods, or voices.

## Technical & Visual Engine Upgrades
- **1080×1920 Full HD Default** + High-Bitrate Shorts Encoding (`-profile:v high -crf 16 -b:a 256k`).
- **9 Cinematic Lighting Moods + 3D Atmospheric Particles**: `horror`, `bloodmoon`, `storm`, `cyberpunk`, `golden`, `noir`, `day`, `sunset`, `night`.
- **15 3D Sets (+6 Viral US Niche Sets)**: `hallway`, `alley`, `rooftop`, `bunker`, `forest`, `courtroom` + all 9 classic sets.
- **Beveled 3D Characters, Dual-Catchlight Glossy Eyes & Glowing Eyes**: 30 presets (+9 US story presets), 31 expressions (+9 thriller/drama expressions), 5 new outfits (`varsity`, `cyber`, `tuxedo`, `flannel`, `glitch`), 5 new 3D accessories (`halo`, `horns`, `visor`, `chain`, `wings`).
- **5 Modern US Caption Themes + 2D Overlays**: `pill` (default), `neon`, `cinema`, `comic`, `classic` + `grain`, `letterbox`, `watermark`, `speedlines`.
- **42 Original Fresh-Seed WAV SFX + `--randomize-sfx`**: Custom `--seed` per channel + per-video pitch & tilt-EQ randomization in `bs.py mix`.

## End-to-End Workflow
```bash
# 1. Initialize project
python3 scripts/bs.py init projects/my-short

# 2. Run Master Creator + All-5-NO Monetization Audit & Auto-Standardizer
python3 scripts/analyzer.py projects/my-short --fix --history projects/

# 3. Export Voiceover Storytelling Psychology script + 2026 Shorts SEO pack
python3 scripts/bs.py script projects/my-short
python3 scripts/bs.py align projects/my-short --audio audio/vo.mp3

# 4. Validate 3D scene & render Full HD frames
node scripts/render.mjs check projects/my-short
node scripts/render.mjs preview projects/my-short
node scripts/render.mjs frames projects/my-short --fps 30

# 5. Mix with unique per-video SFX randomization & encode Full HD MP4
python3 scripts/bs.py mix projects/my-short --randomize-sfx
python3 scripts/bs.py encode projects/my-short
```
