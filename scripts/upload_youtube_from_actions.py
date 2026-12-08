from __future__ import annotations

import argparse
import json
import os
import time
from pathlib import Path
from typing import Any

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


def upload(
    session: AuthorizedSession,
    endpoint: str,
    *,
    params: dict[str, str],
    metadata: dict[str, Any],
    media: Path,
    mime: str,
) -> dict[str, Any]:
    total = media.stat().st_size
    begin = session.post(
        endpoint,
        params=params,
        json=metadata,
        headers={
            "X-Upload-Content-Length": str(total),
            "X-Upload-Content-Type": mime,
        },
        timeout=60,
    )
    begin.raise_for_status()
    location = begin.headers["Location"]
    offset = 0
    chunk_size = 16 * 1024 * 1024
    with media.open("rb") as stream:
        while offset < total:
            stream.seek(offset)
            block = stream.read(min(chunk_size, total - offset))
            end = offset + len(block) - 1
            response = None
            for attempt in range(6):
                try:
                    response = session.put(
                        location,
                        data=block,
                        headers={
                            "Content-Length": str(len(block)),
                            "Content-Range": f"bytes {offset}-{end}/{total}",
                        },
                        timeout=180,
                    )
                    if response.status_code in {500, 502, 503, 504}:
                        raise RuntimeError(f"transient YouTube response {response.status_code}")
                    break
                except Exception:
                    if attempt == 5:
                        raise
                    time.sleep(2**attempt)
            if response is None:
                raise RuntimeError("YouTube returned no upload response")
            if response.status_code == 308:
                offset = end + 1
                print(f"[youtube] {offset}/{total} bytes", flush=True)
                continue
            response.raise_for_status()
            return response.json()
    raise RuntimeError("Resumable upload ended without a final response")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--video", type=Path, required=True)
    parser.add_argument("--metadata", type=Path, required=True)
    parser.add_argument("--thumbnail", type=Path, required=True)
    parser.add_argument("--captions", type=Path)
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()

    package = json.loads(args.metadata.read_text(encoding="utf-8"))
    session = AuthorizedSession(credentials())
    channel_response = session.get(
        "https://www.googleapis.com/youtube/v3/channels",
        params={"part": "id,snippet", "mine": "true"},
        timeout=45,
    )
    channel_response.raise_for_status()
    channel = channel_response.json()["items"][0]
    if channel["id"] != EXPECTED_CHANNEL_ID:
        raise RuntimeError(f"Unexpected YouTube channel: {channel['id']}")

    title = package["title"]
    if not isinstance(title, str) or not title.strip() or len(title) > 100:
        raise ValueError("Invalid YouTube title")
    upload_name = args.video

    video = upload(
        session,
        "https://www.googleapis.com/upload/youtube/v3/videos",
        params={
            "uploadType": "resumable",
            "part": "snippet,status",
            "notifySubscribers": "false",
        },
        metadata={
            "snippet": {
                "title": title,
                "description": package["description"],
                "tags": package["tags"],
                "categoryId": package.get("category_id", "28"),
                "defaultLanguage": package.get("language", "en"),
                "defaultAudioLanguage": package.get("language", "en"),
            },
            "status": {
                "privacyStatus": package.get("privacy_status", "private"),
                "selfDeclaredMadeForKids": False,
                "containsSyntheticMedia": True,
            },
        },
        media=upload_name,
        mime="video/mp4",
    )
    video_id = video["id"]
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps({
        "video_id": video_id,
        "url": f"https://www.youtube.com/watch?v={video_id}",
        "state": "uploaded_packaging_not_yet_verified",
    }), encoding="utf-8")

    thumbnail_response = session.post(
        "https://www.googleapis.com/upload/youtube/v3/thumbnails/set",
        params={"videoId": video_id, "uploadType": "media"},
        data=args.thumbnail.read_bytes(),
        headers={"Content-Type": "image/png"},
        timeout=120,
    )
    thumbnail_response.raise_for_status()

    if args.captions is not None:
        upload(
            session,
            "https://www.googleapis.com/upload/youtube/v3/captions",
            params={"uploadType": "resumable", "part": "snippet"},
            metadata={
                "snippet": {
                    "videoId": video_id,
                    "language": package.get("language", "en"),
                    "name": "English",
                    "isDraft": False,
                }
            },
            media=args.captions,
            mime="text/vtt",
        )

    deadline = time.monotonic() + 3600
    item: dict[str, Any] = {}
    while True:
        response = session.get(
            "https://www.googleapis.com/youtube/v3/videos",
            params={
                "part": "id,snippet,status,processingDetails,contentDetails",
                "id": video_id,
            },
            timeout=45,
        )
        response.raise_for_status()
        item = response.json()["items"][0]
        processing = item.get("processingDetails", {}).get("processingStatus")
        print(f"[verify] processing={processing}", flush=True)
        if processing == "succeeded":
            break
        if processing in {"failed", "terminated"}:
            raise RuntimeError(f"YouTube processing ended with {processing}")
        if time.monotonic() >= deadline:
            raise TimeoutError("YouTube processing did not finish in one hour")
        time.sleep(20)

    captions = []
    if args.captions is not None:
        caption_response = session.get(
            "https://www.googleapis.com/youtube/v3/captions",
            params={"part": "id,snippet", "videoId": video_id},
            timeout=45,
        )
        caption_response.raise_for_status()
        captions = caption_response.json().get("items", [])
    snippet = item["snippet"]
    status = item["status"]
    checks = {
        "title_exact": snippet.get("title") == title,
        "description_exact": snippet.get("description") == package["description"],
        "tags_exact": sorted(snippet.get("tags", [])) == sorted(package["tags"]),
        "privacy_exact": status.get("privacyStatus") == package.get("privacy_status", "private"),
        "not_made_for_kids": status.get("madeForKids") is not True,
        "default_language_english": snippet.get("defaultLanguage") == "en",
        "default_audio_language_english": snippet.get("defaultAudioLanguage") == "en",
        "thumbnail_present": bool(snippet.get("thumbnails")),
        "processing_succeeded": item.get("processingDetails", {}).get("processingStatus") == "succeeded",
    }
    if args.captions is not None:
        checks["english_captions_present"] = any(
            track.get("snippet", {}).get("language") == "en" for track in captions
        )
    report = {
        "video_id": video_id,
        "url": f"https://www.youtube.com/watch?v={video_id}",
        "channel_id": channel["id"],
        "channel_title": channel["snippet"]["title"],
        "privacy_status": status.get("privacyStatus"),
        "contains_synthetic_media_requested": True,
        "renamed_upload_file": upload_name.name,
        "checks": checks,
        "status": status,
        "processing_details": item.get("processingDetails", {}),
        "content_details": item.get("contentDetails", {}),
        "caption_tracks": [track.get("snippet", {}) for track in captions],
    }
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2), flush=True)
    if not all(checks.values()):
        failed = [name for name, passed in checks.items() if not passed]
        raise RuntimeError(f"YouTube verification failed: {', '.join(failed)}")


if __name__ == "__main__":
    main()
