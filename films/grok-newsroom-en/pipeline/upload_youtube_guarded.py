from __future__ import annotations

import argparse
import json
import os
import time
import re
import hashlib

import requests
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
    if total < 1:
        raise ValueError("Empty upload")
    begin = session.post(endpoint, params=params, json=metadata,
                         headers={"X-Upload-Content-Length": str(total), "X-Upload-Content-Type": mime}, timeout=60)
    begin.raise_for_status()
    location = begin.headers["Location"]
    offset = 0
    retries = 0
    chunk_size = 16 * 1024 * 1024
    transient = {408, 429, 500, 502, 503, 504}

    def position(response):
        if response.status_code in (200, 201):
            return response.json()
        if response.status_code != 308:
            response.raise_for_status()
            raise RuntimeError(f"Unexpected resumable response {response.status_code}")
        extent = response.headers.get("Range")
        if not extent:
            return 0
        m = re.fullmatch(r"bytes=0-(\\d+)", extent)
        if not m:
            raise RuntimeError("Unexpected server-confirmed byte range")
        result = int(m[1]) + 1
        if not 0 <= result <= total:
            raise RuntimeError("Server-confirmed offset is outside the file")
        return result

    def recover():
        # A network failure might hide a successful final response. Do not start a second session.
        for backoff in range(6):
            time.sleep(min(2 ** backoff, 25))
            try:
                status = session.put(location, data=b"",
                                     headers={"Content-Length":"0","Content-Range":f"bytes */{total}"}, timeout=60)
            except requests.RequestException:
                continue
            if status.status_code in transient:
                continue
            return position(status)
        raise TimeoutError("Cannot confirm existing upload session state; do not insert again blindly")

    with media.open("rb") as stream:
        while offset < total:
            stream.seek(offset)
            block = stream.read(min(chunk_size, total-offset))
            end = offset + len(block) - 1
            try:
                response = session.put(location, data=block,
                                       headers={"Content-Length":str(len(block)),
                                                "Content-Range":f"bytes {offset}-{end}/{total}"}, timeout=180)
                verified = recover() if response.status_code in transient else position(response)
            except requests.RequestException:
                verified = recover()
            if isinstance(verified, dict):
                return verified
            if verified > offset:
                print(f"[youtube] {verified}/{total} confirmed bytes", flush=True)
                retries = 0
            else:
                retries += 1
                if retries >= 6:
                    raise RuntimeError("Upload cursor stopped advancing; do not start a new insert")
            offset = verified
    done = recover()
    if not isinstance(done, dict):
        raise RuntimeError("All bytes confirmed but upload completion is not yet verified")
    return done

def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--video", type=Path, required=True)
    parser.add_argument("--metadata", type=Path, required=True)
    parser.add_argument("--thumbnail", type=Path, required=True)
    parser.add_argument("--captions", type=Path)
    parser.add_argument("--report", type=Path, required=True)
    parser.add_argument("--resume-video-id")
    parser.add_argument("--prior-packaging", type=Path)
    args = parser.parse_args()

    package = json.loads(args.metadata.read_text(encoding="utf-8"))
    session = AuthorizedSession(credentials())
    channel_response = session.get(
        "https://www.googleapis.com/youtube/v3/channels",
        params={"part": "id,snippet,contentDetails", "mine": "true"},
        timeout=45,
    )
    channel_response.raise_for_status()
    channel = channel_response.json()["items"][0]
    if channel["id"] != EXPECTED_CHANNEL_ID:
        raise RuntimeError(f"Unexpected YouTube channel: {channel['id']}")

    if package.get("privacy_status") != "unlisted":
        raise ValueError("This release is authorized only as unlisted")
    title = package["title"]
    if not isinstance(title, str) or not title.strip() or len(title) > 100:
        raise ValueError("Invalid YouTube title")
    upload_name = args.video

    receipt = {}
    if args.prior_packaging:
        receipt = json.loads(args.prior_packaging.read_text(encoding="utf-8"))
    if args.resume_video_id:
        if not re.fullmatch(r"[a-zA-Z0-9_-]{11}", args.resume_video_id):
            raise ValueError("Invalid existing YouTube video ID")
        video_id = args.resume_video_id
        existing = session.get("https://www.googleapis.com/youtube/v3/videos",
            params={"part":"snippet,status","id":video_id}, timeout=45)
        existing.raise_for_status()
        items = existing.json()["items"]
        if len(items) != 1 or items[0]["snippet"].get("channelId") != EXPECTED_CHANNEL_ID or items[0]["snippet"].get("title") != title or items[0]["status"].get("privacyStatus") != "unlisted":
            raise RuntimeError("Existing video does not match the authorized package")
        if receipt and receipt.get("video_id") != video_id:
            raise RuntimeError("Prior receipt belongs to a different video")
    else:
        if receipt or args.report.exists():
            raise RuntimeError("An existing upload receipt must be resumed by its video ID")
        uploads = channel.get("contentDetails", {}).get("relatedPlaylists", {}).get("uploads")
        if not uploads:
            raise RuntimeError("Cannot check for an existing upload on the authorized channel")
        already = session.get("https://www.googleapis.com/youtube/v3/playlistItems",
            params={"part":"snippet,contentDetails","playlistId":uploads,"maxResults":50}, timeout=45)
        already.raise_for_status()
        for recent in already.json().get("items", []):
            if recent.get("snippet", {}).get("title") == title:
                vid = recent.get("contentDetails", {}).get("videoId", "unknown")
                raise RuntimeError(f"Matching existing upload {vid}; verify it before any new insert")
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
        receipt["synthetic_disclosure_write_echo"] = video.get("status", {}).get("containsSyntheticMedia")
    receipt.update(video_id=video_id, url=f"https://www.youtube.com/watch?v={video_id}",
                   state="uploaded_packaging_not_yet_verified")
    args.report.parent.mkdir(parents=True, exist_ok=True)
    def save_receipt():
        temp = args.report.with_suffix(".tmp")
        temp.write_text(json.dumps(receipt,indent=2),encoding="utf-8")
        temp.replace(args.report)
    save_receipt()

    thumbnail_response = session.post(
        "https://www.googleapis.com/upload/youtube/v3/thumbnails/set",
        params={"videoId": video_id, "uploadType": "media"},
        data=args.thumbnail.read_bytes(),
        headers={"Content-Type": "image/png"},
        timeout=120,
    )
    thumbnail_response.raise_for_status()
    receipt['thumbnail_set_response'] = thumbnail_response.json()
    receipt['thumbnail_sha256'] = hashlib.sha256(args.thumbnail.read_bytes()).hexdigest()
    save_receipt()

    if args.captions is not None and not receipt.get("caption_track_id"):
        track = upload(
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
        receipt["caption_track_id"] = track["id"]
        receipt["captions_sha256"] = hashlib.sha256(args.captions.read_bytes()).hexdigest()
        save_receipt()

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
        cap_deadline = time.monotonic() + 900
        while True:
            caption_response = session.get(
                "https://www.googleapis.com/youtube/v3/captions",
                params={"part": "id,snippet", "videoId": video_id},
                timeout=45,
            )
            caption_response.raise_for_status()
            captions = caption_response.json().get("items", [])
            own = next((x for x in captions if x.get("id") == receipt.get("caption_track_id")), {})
            state = own.get("snippet", {}).get("status")
            if state == "serving":
                break
            if state == "failed" or time.monotonic() >= cap_deadline:
                raise RuntimeError("Supplied English caption track is not serving")
            time.sleep(20)
    snippet = item["snippet"]
    status = item["status"]
    checks = {
        "title_exact": snippet.get("title") == title,
        "description_exact": snippet.get("description") == package["description"],
        "tags_exact": sorted(snippet.get("tags", [])) == sorted(package["tags"]),
        "privacy_exact": status.get("privacyStatus") == package.get("privacy_status", "private"),
        "not_made_for_kids": status.get("selfDeclaredMadeForKids") is False and status.get("madeForKids") is not True,
        "default_language_english": snippet.get("defaultLanguage") == "en",
        "default_audio_language_english": snippet.get("defaultAudioLanguage") == "en",
        "custom_thumbnail_set": bool(receipt.get("thumbnail_set_response", {}).get("items")) and item.get("contentDetails", {}).get("hasCustomThumbnail") is True,
        "synthetic_disclosure_write_echo": receipt.get("synthetic_disclosure_write_echo") is True,
        "processing_succeeded": item.get("processingDetails", {}).get("processingStatus") == "succeeded",
    }
    if args.captions is not None:
        checks["english_captions_present"] = any(
            track.get("id") == receipt.get("caption_track_id") and track.get("snippet", {}).get("language") == "en" and not track.get("snippet", {}).get("isDraft") and track.get("snippet", {}).get("status") == "serving" and track.get("snippet", {}).get("trackKind") != "ASR" for track in captions
        )
    report = {
        **receipt,
        "state": "verified" if all(checks.values()) else "uploaded_verification_incomplete",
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
