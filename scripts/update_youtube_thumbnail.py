from __future__ import annotations

import argparse
import json
import os
import time
from pathlib import Path

from google.auth.transport.requests import AuthorizedSession, Request
from google.oauth2.credentials import Credentials


SCOPES = (
    "https://www.googleapis.com/auth/youtube.upload",
    "https://www.googleapis.com/auth/youtube.readonly",
    "https://www.googleapis.com/auth/youtube.force-ssl",
)
EXPECTED_CHANNEL_ID = "UCGkwLQSWnG93Uabny5qo3sA"


def credentials() -> Credentials:
    token = json.loads(os.environ["YOUTUBE_TOKEN_JSON"])
    creds = Credentials.from_authorized_user_info(token, SCOPES)
    if creds.expired and creds.refresh_token:
        creds.refresh(Request())
    if not creds.valid:
        raise RuntimeError("Stored YouTube OAuth credentials are not valid")
    return creds


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--video-id", required=True)
    parser.add_argument("--thumbnail", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()

    session = AuthorizedSession(credentials())
    video_response = session.get(
        "https://www.googleapis.com/youtube/v3/videos",
        params={"part": "id,snippet,status,contentDetails", "id": args.video_id},
        timeout=45,
    )
    video_response.raise_for_status()
    items = video_response.json().get("items", [])
    if not items:
        raise RuntimeError("YouTube video was not found")
    if items[0]["snippet"].get("channelId") != EXPECTED_CHANNEL_ID:
        raise RuntimeError("The video belongs to an unexpected YouTube channel")

    thumbnail_response = session.post(
        "https://www.googleapis.com/upload/youtube/v3/thumbnails/set",
        params={"videoId": args.video_id, "uploadType": "media"},
        data=args.thumbnail.read_bytes(),
        headers={"Content-Type": "image/png"},
        timeout=120,
    )
    thumbnail_response.raise_for_status()
    result = thumbnail_response.json()
    time.sleep(5)

    verify_response = session.get(
        "https://www.googleapis.com/youtube/v3/videos",
        params={"part": "id,snippet,status,contentDetails", "id": args.video_id},
        timeout=45,
    )
    verify_response.raise_for_status()
    item = verify_response.json()["items"][0]
    checks = {
        "expected_channel": item["snippet"].get("channelId") == EXPECTED_CHANNEL_ID,
        "custom_thumbnail_response_present": bool(result.get("items")),
        "thumbnail_sizes_present": bool(item["snippet"].get("thumbnails")),
        "video_remains_private": item["status"].get("privacyStatus") == "private",
        "video_remains_processed": item["status"].get("uploadStatus") == "processed",
    }
    report = {
        "video_id": args.video_id,
        "url": f"https://www.youtube.com/watch?v={args.video_id}",
        "thumbnail_file": args.thumbnail.name,
        "thumbnail_sha256": __import__("hashlib").sha256(args.thumbnail.read_bytes()).hexdigest(),
        "checks": checks,
        "thumbnail_api_response": result,
    }
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2), flush=True)
    if not all(checks.values()):
        failed = [name for name, passed in checks.items() if not passed]
        raise RuntimeError(f"Thumbnail verification failed: {', '.join(failed)}")


if __name__ == "__main__":
    main()

