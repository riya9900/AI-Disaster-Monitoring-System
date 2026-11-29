"""Optional connector for Bluesky's official public API (AT Protocol).

Disabled unless BLUESKY_HANDLE and BLUESKY_APP_PASSWORD are set.  Uses only official
endpoints (com.atproto.server.createSession, app.bsky.feed.searchPosts) - no scraping.

NOTE: this module could not be tested in development because it needs real credentials.
Create an *app password* in Bluesky settings (never use your main password).
"""
from __future__ import annotations

import httpx

from ..config import get_settings

BASE = "https://bsky.social/xrpc"
QUERIES = ["flood rescue", "earthquake help", "fire emergency", "बाढ़ बचाओ", "ਹੜ੍ਹ ਮਦਦ"]


def is_configured() -> bool:
    s = get_settings()
    return bool(s.bluesky_handle and s.bluesky_app_password)


def fetch_posts(query: str, limit: int = 25) -> list[dict]:
    s = get_settings()
    if not is_configured():
        raise RuntimeError("Bluesky integration is not configured")
    with httpx.Client(timeout=20) as client:
        r = client.post(f"{BASE}/com.atproto.server.createSession",
                        json={"identifier": s.bluesky_handle, "password": s.bluesky_app_password})
        r.raise_for_status()
        token = r.json()["accessJwt"]
        r = client.get(f"{BASE}/app.bsky.feed.searchPosts", params={"q": query, "limit": min(limit, 100)},
                       headers={"Authorization": f"Bearer {token}"})
        r.raise_for_status()
        out = []
        for p in r.json().get("posts", []):
            text = (p.get("record") or {}).get("text", "")
            if text:
                out.append({"uri": p["uri"], "text": text, "author": p.get("author", {}).get("handle", ""),
                            "created_at": (p.get("record") or {}).get("createdAt")})
        return out
