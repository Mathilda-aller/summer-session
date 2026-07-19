"""Collect public comments with the official YouTube Data API v3.

Selected videos come from data/source_manifest.csv. Raw output excludes author
display names and is ignored by Git until the team reviews it.
"""

from __future__ import annotations

import argparse
import csv
import json
import os
import sys
import time
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen


ROOT = Path(__file__).resolve().parents[1]
API_ROOT = "https://www.googleapis.com/youtube/v3"
DEFAULT_MANIFEST = ROOT / "data" / "source_manifest.csv"
DEFAULT_OUTPUT = ROOT / "data" / "raw" / "youtube_comments.jsonl"


class YouTubeAPIError(RuntimeError):
    """Readable API failure that never exposes credentials."""


@dataclass(frozen=True)
class Source:
    video_id: str
    url: str
    period: str
    content_type: str


def load_dotenv(path: Path) -> None:
    if not path.exists():
        return
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


def get_api_key() -> str:
    load_dotenv(ROOT / ".env")
    key = os.environ.get("YOUTUBE_API_KEY", "").strip()
    if not key or key == "replace_with_your_key":
        raise YouTubeAPIError(
            "YOUTUBE_API_KEY is unavailable. Copy .env.example to .env, "
            "insert the key locally, and run again."
        )
    return key


def read_sources(path: Path) -> list[Source]:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    sources = [
        Source(
            video_id=row["source_video"].strip(),
            url=row["url"].strip(),
            period=row["period"].strip(),
            content_type=row["content_type"].strip(),
        )
        for row in rows
        if row.get("status", "").strip().lower() == "selected"
    ]
    if not sources:
        raise ValueError(f"No selected videos found in {path}")
    if {source.period for source in sources} != {"pre", "post"}:
        raise ValueError("The manifest must include selected pre and post videos.")
    if len({source.video_id for source in sources}) != len(sources):
        raise ValueError("source_video values must be unique.")
    return sources


def error_reason(payload: bytes) -> str:
    try:
        parsed = json.loads(payload.decode("utf-8", errors="replace"))
        errors = parsed.get("error", {}).get("errors", [])
        if errors:
            return errors[0].get("reason") or errors[0].get("message") or "API error"
        return parsed.get("error", {}).get("message", "API error")
    except (json.JSONDecodeError, AttributeError):
        return payload.decode("utf-8", errors="replace")[:240]


def api_get(resource: str, params: dict[str, Any], api_key: str) -> dict[str, Any]:
    query = urlencode({**params, "key": api_key})
    request = Request(
        f"{API_ROOT}/{resource}?{query}",
        headers={"Accept": "application/json", "User-Agent": "summer-session-report/1.0"},
    )
    for attempt in range(4):
        try:
            with urlopen(request, timeout=40) as response:
                return json.load(response)
        except HTTPError as exc:
            reason = error_reason(exc.read())
            if exc.code in {429, 500, 502, 503, 504} and attempt < 3:
                time.sleep(2**attempt)
                continue
            raise YouTubeAPIError(
                f"YouTube API {resource} failed with HTTP {exc.code}: {reason}"
            ) from None
        except (URLError, TimeoutError) as exc:
            if attempt < 3:
                time.sleep(2**attempt)
                continue
            raise YouTubeAPIError(f"YouTube API network failure: {exc}") from None
    raise AssertionError("unreachable")


def fetch_video_metadata(sources: list[Source], api_key: str) -> dict[str, dict[str, Any]]:
    response = api_get(
        "videos",
        {
            "part": "snippet,statistics,status",
            "id": ",".join(source.video_id for source in sources),
            "maxResults": 50,
        },
        api_key,
    )
    metadata: dict[str, dict[str, Any]] = {}
    for item in response.get("items", []):
        snippet = item.get("snippet", {})
        statistics = item.get("statistics", {})
        status = item.get("status", {})
        metadata[item["id"]] = {
            "video_id": item["id"],
            "title": snippet.get("title"),
            "channel_title": snippet.get("channelTitle"),
            "published_at": snippet.get("publishedAt"),
            "default_language": snippet.get("defaultLanguage"),
            "comment_count": int(statistics.get("commentCount", 0)),
            "view_count": int(statistics.get("viewCount", 0)),
            "like_count": int(statistics.get("likeCount", 0)),
            "privacy_status": status.get("privacyStatus"),
        }
    missing = [source.video_id for source in sources if source.video_id not in metadata]
    if missing:
        raise YouTubeAPIError(f"Video metadata was unavailable for: {', '.join(missing)}")
    return metadata


def normalize_comment(
    item: dict[str, Any], source: Source, *, parent_id: str | None, is_reply: bool
) -> dict[str, Any]:
    snippet = item.get("snippet", {})
    author_channel = snippet.get("authorChannelId") or {}
    return {
        "comment_id": item.get("id"),
        "parent_id": parent_id,
        "is_reply": is_reply,
        "video_id": source.video_id,
        "source_video": source.video_id,
        "source_url": source.url,
        "period": source.period,
        "text": snippet.get("textDisplay") or snippet.get("textOriginal") or "",
        "published_at": snippet.get("publishedAt"),
        "updated_at": snippet.get("updatedAt"),
        "like_count": int(snippet.get("likeCount", 0)),
        "author_channel_id": author_channel.get("value"),
    }


def fetch_replies(
    parent_id: str, source: Source, api_key: str, remaining: int
) -> list[dict[str, Any]]:
    replies: list[dict[str, Any]] = []
    page_token: str | None = None
    while remaining > 0:
        params: dict[str, Any] = {
            "part": "snippet",
            "parentId": parent_id,
            "maxResults": min(100, remaining),
            "textFormat": "plainText",
        }
        if page_token:
            params["pageToken"] = page_token
        response = api_get("comments", params, api_key)
        for item in response.get("items", []):
            replies.append(normalize_comment(item, source, parent_id=parent_id, is_reply=True))
            remaining -= 1
            if remaining == 0:
                break
        page_token = response.get("nextPageToken")
        if not page_token:
            break
    return replies


def fetch_comments(
    source: Source, api_key: str, limit: int, include_replies: bool
) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    page_token: str | None = None
    while len(records) < limit:
        params: dict[str, Any] = {
            "part": "snippet",
            "videoId": source.video_id,
            "maxResults": min(100, limit - len(records)),
            "order": "time",
            "textFormat": "plainText",
        }
        if page_token:
            params["pageToken"] = page_token
        response = api_get("commentThreads", params, api_key)
        for thread in response.get("items", []):
            thread_snippet = thread.get("snippet", {})
            top_level = thread_snippet.get("topLevelComment", {})
            top_record = normalize_comment(top_level, source, parent_id=None, is_reply=False)
            records.append(top_record)
            remaining = limit - len(records)
            if include_replies and int(thread_snippet.get("totalReplyCount", 0)) and remaining:
                records.extend(fetch_replies(top_record["comment_id"], source, api_key, remaining))
            if len(records) >= limit:
                break
        page_token = response.get("nextPageToken")
        if not page_token:
            break
    return records[:limit]


def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def write_jsonl(path: Path, records: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temp_path = path.with_suffix(path.suffix + ".tmp")
    with temp_path.open("w", encoding="utf-8", newline="\n") as handle:
        for record in records:
            handle.write(json.dumps(record, ensure_ascii=False) + "\n")
    temp_path.replace(path)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--max-comments-per-video", type=int, default=400)
    parser.add_argument("--include-replies", action="store_true")
    parser.add_argument("--metadata-only", action="store_true")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    try:
        api_key = get_api_key()
        sources = read_sources(args.manifest)
        metadata = fetch_video_metadata(sources, api_key)
        write_json(args.output.parent / "video_metadata.json", metadata)
        for source in sources:
            item = metadata[source.video_id]
            print(
                f"{source.period:>4}  {source.video_id}  comments={item['comment_count']:<6}  "
                f"{item['title']}"
            )
        if args.metadata_only:
            print("Metadata validation completed; no comments were collected.")
            return 0

        records: list[dict[str, Any]] = []
        failures: list[dict[str, str]] = []
        for source in sources:
            try:
                collected = fetch_comments(
                    source, api_key, args.max_comments_per_video, args.include_replies
                )
                records.extend(collected)
                print(f"Collected {len(collected):>4} comments from {source.video_id}")
            except YouTubeAPIError as exc:
                failures.append({"video_id": source.video_id, "error": str(exc)})
                print(f"Skipped {source.video_id}: {exc}", file=sys.stderr)
        if not records:
            raise YouTubeAPIError("No comments were collected from the selected videos.")
        write_jsonl(args.output, records)
        write_json(
            args.output.parent / "collection_summary.json",
            {
                "collected_at": datetime.now(timezone.utc).isoformat(),
                "record_count": len(records),
                "selected_video_count": len(sources),
                "successful_video_count": len(sources) - len(failures),
                "include_replies": args.include_replies,
                "max_comments_per_video": args.max_comments_per_video,
                "failures": failures,
            },
        )
        print(f"Wrote {len(records)} records to {args.output}")
        return 0 if not failures else 2
    except (YouTubeAPIError, ValueError, KeyError) as exc:
        print(f"Collection failed: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
