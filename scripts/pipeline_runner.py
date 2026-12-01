#!/usr/bin/env python3
"""BloxCine Pro v4.1 — Full End-to-End Autonomous Pipeline:
story.json -> Analyzer (--fix, All-5-NO) -> Edge-TTS VO & Sync -> 3D 1080p Render
-> Randomized SFX Mix -> Full HD Shorts Encode -> Direct YouTube Publish -> Telegram Report."""
import json, os, subprocess, sys, traceback

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import analyzer, youtube_publish, telegram_notify

def run(cmd, cwd=ROOT):
    print(f">>> {' '.join(cmd)}", flush=True)
    subprocess.run(cmd, cwd=cwd, check=True)

def main():
    proj = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "projects", "inbox"))
    privacy = os.environ.get("UPLOAD_PRIVACY", "public").strip().lower()
    if privacy not in ("public", "unlisted", "private"):
        privacy = "public"

    try:
        # 1. Analyze & Auto-Standardize (1080x1920, non-yellow captions, 3s rule, All 5 = NO)
        story_file = analyzer.resolve_story_path(proj)
        story = json.load(open(story_file, encoding="utf-8"))
        audit = analyzer.analyze_story(story, fix=True)
        if audit["fixes"]:
            json.dump(audit["story"], open(story_file, "w", encoding="utf-8"), indent=2)
            audit = analyzer.analyze_story(audit["story"], fix=False)
        title = audit["story"].get("title", "BloxCine Short")
        score = audit["score"]
        grade = audit["grade"]
        all5 = "PASS (All 5 = NO)" if audit["all_five_no"] else "CHECK Q1-Q5"
        print(f"[pipeline] Audit Score: {score}/100 ({grade}) | {all5}")

        # 2. Export Voiceover Psychology + SEO Pack
        run([sys.executable, "scripts/bs.py", "script", proj])

        # 3. ₹0 Edge-TTS Voiceover + exact timing.json
        run([sys.executable, "scripts/edge_voice_align.py", proj])

        # 4. 3D Scene Check + 1080x1920 Full HD Frame Render
        run(["node", "scripts/render.mjs", "check", proj])
        run(["node", "scripts/render.mjs", "frames", proj, "--fps", "24", "--workers", "4", "--scale", "0.6667"])
        # 5. Unique Randomized SFX Mix + High-Bitrate Full HD Shorts Encode
        run([sys.executable, "scripts/bs.py", "mix", proj, "--randomize-sfx"])
        final_mp4 = os.path.join(proj, "out", "final.mp4")
        run([sys.executable, "scripts/bs.py", "encode", proj, "--out", final_mp4])

        # 6. Direct YouTube Publish + Auto First-Comment
        yt_res = youtube_publish.publish_short(proj, final_mp4, privacy=privacy)

        # 7. Deliver Final MP4 + YouTube Link + Audit Score to Telegram
        yt_line = (
            f"🚀 <b>YouTube Live ({yt_res['privacy']}):</b> {yt_res['url']}\n"
            f"🏷️ <b>SEO Title:</b> {yt_res['title']}"
            if yt_res
            else "ℹ️ <b>YouTube:</b> Secrets not configured yet (MP4 ready below)."
        )
        caption = (
            f"🎬 <b>BloxCine Pro v4.1 — Ready!</b>\n"
            f"📌 <b>Story:</b> {title}\n"
            f"🛡️ <b>Audit:</b> {score}/100 ({grade}) | {all5}\n"
            f"{yt_line}"
        )
        telegram_notify.send_video(final_mp4, caption)
        print("[pipeline] Complete!")

    except Exception as e:
        err = f"❌ <b>BloxCine Render/Publish Failed!</b>\n<code>{str(e)[:600]}</code>"
        telegram_notify.send_message(err)
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()
