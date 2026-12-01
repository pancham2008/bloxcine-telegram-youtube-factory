#!/usr/bin/env python3
"""BloxCine Pro v4.1 — ₹0 Edge-TTS Voiceover Generator + Exact timing.json Sync.
Generates audio/vo.mp3 line-by-line and builds exact build/timing.json so 3D shots
and animated captions lock to the spoken voiceover with zero paid API cost."""
import asyncio, json, os, re, subprocess, sys, time
import edge_tts

FALLBACK_VOICES = [
    "en-US-ChristopherNeural",
    "en-US-AndrewMultilingualNeural",
    "en-US-SteffanNeural",
    "en-US-EricNeural",
    "en-US-GuyNeural",
]

BEAT_PROSODY = {
    "hook":    ("+6%",  "+2Hz"),
    "lockin":  ("+2%",  "+0Hz"),
    "setup":   ("+0%",  "+0Hz"),
    "tension": ("-6%",  "-4Hz"),
    "rehook":  ("+4%",  "+1Hz"),
    "climax":  ("+5%",  "+2Hz"),
    "payoff":  ("-2%",  "-2Hz"),
    "cta":     ("+2%",  "+1Hz"),
}

def plain(text):
    return re.sub(r"\*", "", text or "").strip()

def ffprobe_duration(path):
    cmd = [
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", path
    ]
    out = subprocess.check_output(cmd, text=True).strip()
    return float(out) if out else 0.6

async def synth_clip(text, out_mp3, voice, rate="+0%", pitch="+0Hz"):
    voices_to_try = [voice] + [v for v in FALLBACK_VOICES if v != voice]
    last_err = None
    for v in voices_to_try:
        for attempt in range(3):
            try:
                comm = edge_tts.Communicate(text, voice=v, rate=rate, pitch=pitch)
                await comm.save(out_mp3)
                if os.path.exists(out_mp3) and os.path.getsize(out_mp3) > 500:
                    return v
            except Exception as e:
                last_err = e
                await asyncio.sleep(1.2 * (attempt + 1))
    raise RuntimeError(f"Edge-TTS failed for line '{text[:40]}': {last_err}")

async def build_voiceover(proj):
    story_path = os.path.join(proj, "story.json")
    with open(story_path, "r", encoding="utf-8") as f:
        story = json.load(f)

    audio_dir = os.path.join(proj, "audio")
    build_dir = os.path.join(proj, "build")
    clips_dir = os.path.join(build_dir, "vo_clips")
    os.makedirs(audio_dir, exist_ok=True)
    os.makedirs(clips_dir, exist_ok=True)

    voice = story.get("voice_profile") or FALLBACK_VOICES[0]
    if "Neural" not in voice:
        voice = FALLBACK_VOICES[0]

    concat_list = []
    timing_lines = []
    cursor = float(story.get("lead", 0.15))

    # Leading silence if cursor > 0
    if cursor > 0.02:
        lead_wav = os.path.join(clips_dir, "000_lead.wav")
        subprocess.run([
            "ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"anullsrc=r=44100:cl=mono",
            "-t", f"{cursor:.3f}", lead_wav
        ], check=True)
        concat_list.append(lead_wav)

    line_idx = 0
    for si, sh in enumerate(story.get("shots", [])):
        beat = sh.get("beat", "setup")
        rate, pitch = BEAT_PROSODY.get(beat, ("+0%", "+0Hz"))
        lines = sh.get("lines", [])
        for li, l in enumerate(lines):
            raw_text = l.get("text", "") if isinstance(l, dict) else str(l)
            clean_txt = plain(raw_text)
            if not clean_txt:
                dur = float(l.get("dur", 0.5)) if isinstance(l, dict) else 0.5
                sil = os.path.join(clips_dir, f"sil_{line_idx:03d}.wav")
                subprocess.run([
                    "ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono",
                    "-t", f"{dur:.3f}", sil
                ], check=True)
                concat_list.append(sil)
                timing_lines.append({"text": raw_text, "start": round(cursor, 3), "end": round(cursor + dur, 3)})
                cursor += dur
                line_idx += 1
                continue

            mp3_path = os.path.join(clips_dir, f"line_{line_idx:03d}.mp3")
            wav_path = os.path.join(clips_dir, f"line_{line_idx:03d}.wav")
            used_v = await synth_clip(clean_txt, mp3_path, voice, rate=rate, pitch=pitch)
            subprocess.run([
                "ffmpeg", "-v", "error", "-y", "-i", mp3_path,
                "-af", "silenceremove=start_periods=1:start_threshold=-45dB:stop_periods=-1:stop_duration=0.12:stop_threshold=-45dB",
                "-ar", "44100", "-ac", "1", wav_path
            ], check=True)
            dur = max(0.35, ffprobe_duration(wav_path))
            concat_list.append(wav_path)
            start_t = cursor
            end_t = cursor + dur
            timing_lines.append({"text": raw_text, "start": round(start_t, 3), "end": round(end_t, 3)})
            cursor = end_t

            # Small natural breath gap between lines / shots
            pause = float(l.get("pause", 0.08)) if isinstance(l, dict) else 0.08
            if li == len(lines) - 1:
                pause += float(sh.get("hold", 0.14))
            if pause > 0.02:
                gap_wav = os.path.join(clips_dir, f"gap_{line_idx:03d}.wav")
                subprocess.run([
                    "ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono",
                    "-t", f"{pause:.3f}", gap_wav
                ], check=True)
                concat_list.append(gap_wav)
                cursor += pause
            line_idx += 1

    # Concatenate all clips into audio/vo.mp3
    list_file = os.path.join(clips_dir, "concat.txt")
    with open(list_file, "w", encoding="utf-8") as f:
        for p in concat_list:
            f.write(f"file '{os.path.abspath(p)}'\n")

    vo_out = os.path.join(audio_dir, "vo.mp3")
    subprocess.run([
        "ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", list_file,
        "-c:a", "libmp3lame", "-b:a", "192k", vo_out
    ], check=True)

    timing = {
        "source": "edge-tts",
        "voice": voice,
        "duration": round(cursor + 0.2, 3),
        "lines": timing_lines,
    }
    timing_path = os.path.join(build_dir, "timing.json")
    with open(timing_path, "w", encoding="utf-8") as f:
        json.dump(timing, f, indent=2)

    print(f"[edge_voice_align] Built {vo_out} ({timing['duration']:.2f}s, {len(timing_lines)} lines, voice={voice})")
    return timing

if __name__ == "__main__":
    proj = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else "projects/inbox")
    asyncio.run(build_voiceover(proj))
