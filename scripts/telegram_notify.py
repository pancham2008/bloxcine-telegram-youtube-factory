#!/usr/bin/env python3
"""BloxCine Pro v4.1 — Telegram Notifier & MP4 Delivery."""
import os, requests

def send_message(text):
    tok = os.environ.get("TELEGRAM_BOT_TOKEN")
    cid = os.environ.get("TELEGRAM_CHAT_ID")
    if not (tok and cid):
        return
    requests.post(
        f"https://api.telegram.org/bot{tok}/sendMessage",
        json={"chat_id": cid, "text": text, "parse_mode": "HTML", "disable_web_page_preview": False},
        timeout=30,
    )

def send_video(video_path, caption):
    tok = os.environ.get("TELEGRAM_BOT_TOKEN")
    cid = os.environ.get("TELEGRAM_CHAT_ID")
    if not (tok and cid) or not os.path.exists(video_path):
        return
    size_mb = os.path.getsize(video_path) / (1024 * 1024)
    if size_mb > 48:
        send_message(caption + f"\n\n⚠️ Video size ({size_mb:.1f} MB) > 48 MB Telegram limit — check GitHub Artifact / YouTube link above.")
        return
    with open(video_path, "rb") as f:
        r = requests.post(
            f"https://api.telegram.org/bot{tok}/sendVideo",
            data={"chat_id": cid, "caption": caption[:1020], "parse_mode": "HTML", "supports_streaming": "true"},
            files={"video": (os.path.basename(video_path), f, "video/mp4")},
            timeout=180,
        )
    if not r.ok:
        send_message(caption + f"\n\n(Telegram video upload note: {r.status_code})")
