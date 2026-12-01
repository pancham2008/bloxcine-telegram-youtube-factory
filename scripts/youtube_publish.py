#!/usr/bin/env python3
"""BloxCine Pro v4.1 — Direct YouTube Shorts Publisher + Auto First-Comment."""
import json, os, sys
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

SCOPES = [
    "https://www.googleapis.com/auth/youtube.upload",
    "https://www.googleapis.com/auth/youtube.force-ssl",
]

def get_youtube_client():
    cid = os.environ.get("YT_CLIENT_ID")
    csec = os.environ.get("YT_CLIENT_SECRET")
    rtok = os.environ.get("YT_REFRESH_TOKEN")
    if not (cid and csec and rtok):
        return None
    creds = Credentials(
        token=None,
        refresh_token=rtok,
        token_uri="https://oauth2.googleapis.com/token",
        client_id=cid,
        client_secret=csec,
        scopes=SCOPES,
    )
    creds.refresh(Request())
    return build("youtube", "v3", credentials=creds)

def publish_short(proj, video_path, privacy="public"):
    yt = get_youtube_client()
    if yt is None:
        print("[youtube_publish] YT_CLIENT_ID/SECRET/REFRESH_TOKEN not set — skipping YouTube upload.")
        return None

    with open(os.path.join(proj, "story.json"), "r", encoding="utf-8") as f:
        story = json.load(f)

    seo = story.get("seo") or {}
    raw_title = (seo.get("title") or story.get("title") or "BloxCine Short").strip()
    if "#shorts" not in raw_title.lower():
        title = (raw_title[:88] + " #Shorts").strip()
    else:
        title = raw_title[:98]

    keywords = seo.get("keywords") or ["3d animation", "animated short", "storytime", "shorts"]
    hashtags = " ".join(f"#{k.replace(' ', '')}" for k in keywords[:6])
    bonus = seo.get("description_bonus_fact") or "Did you catch the hidden detail in the opening shot? Watch again closely!"
    description = f"{bonus}\n\n{hashtags} #Shorts"

    body = {
        "snippet": {
            "title": title,
            "description": description,
            "tags": keywords[:15],
            "categoryId": "24",  # Entertainment
            "defaultLanguage": "en",
        },
        "status": {
            "privacyStatus": privacy,
            "selfDeclaredMadeForKids": False,
        },
    }

    media = MediaFileUpload(video_path, mimetype="video/mp4", resumable=True, chunksize=4 * 1024 * 1024)
    req = yt.videos().insert(part="snippet,status", body=body, media_body=media)
    resp = None
    while resp is None:
        _, resp = req.next_chunk()

    vid_id = resp["id"]
    url = f"https://www.youtube.com/shorts/{vid_id}"
    print(f"[youtube_publish] Uploaded ({privacy}): {url}")

    # Auto First-Comment for engagement boost
    first_comment = seo.get("first_comment")
    if first_comment and privacy != "private":
        try:
            yt.commentThreads().insert(
                part="snippet",
                body={
                    "snippet": {
                        "videoId": vid_id,
                        "topLevelComment": {"snippet": {"textOriginal": first_comment}},
                    }
                },
            ).execute()
            print("[youtube_publish] Posted Auto First-Comment!")
        except Exception as e:
            print(f"[youtube_publish] First-comment skipped: {e}")

    return {"video_id": vid_id, "url": url, "title": title, "privacy": privacy}

if __name__ == "__main__":
    proj = os.path.abspath(sys.argv[1])
    mp4 = os.path.abspath(sys.argv[2])
    priv = os.environ.get("UPLOAD_PRIVACY", "public")
    publish_short(proj, mp4, privacy=priv)
