"""Sprites connector client (GitHub).

On a Sprite, the GitHub credential lives in the Fly.io organization and
is injected by the Sprites gateway — it never enters the Sprite, so this
code contains no token and sends no Authorization header.

Discovery order:
1. `sprite-env connectors find github --json` (documented Sprites 2 flow)
   -> connector.gateway_base_url when match == "connected".
2. SPRITES_GATEWAY_BASE_URL / CONNECTOR_GATEWAY_BASE_URL env override
   (e.g. http://sprite.internal/v1/gateway/github/<connection_id>).
3. Local demo fixture, so the agent is fully runnable off-Sprite.
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import urllib.request
import urllib.error
from pathlib import Path

from .agent import Item

FIXTURE = Path(__file__).resolve().parent.parent / "data" / "demo_items.json"


def discover_gateway() -> tuple[str | None, str]:
    """Return (gateway_base_url, how_we_found_it)."""
    for var in ("SPRITES_GATEWAY_BASE_URL", "CONNECTOR_GATEWAY_BASE_URL"):
        if os.environ.get(var):
            return os.environ[var].rstrip("/"), f"env:{var}"
    exe = shutil.which("sprite-env")
    if exe:
        try:
            out = subprocess.run(
                [exe, "connectors", "find", "github", "--json"],
                capture_output=True, text=True, timeout=20)
            data = json.loads(out.stdout or "{}")
            conn = data.get("connector") or {}
            if data.get("match") == "connected" and conn.get("gateway_base_url"):
                return conn["gateway_base_url"].rstrip("/"), "sprite-env"
            return None, f"sprite-env match={data.get('match')}: {data.get('next_step','')}"
        except (ValueError, OSError, subprocess.SubprocessError) as e:
            return None, f"sprite-env failed: {e}"
    return None, "no sprite-env on this machine (local demo mode)"


def fetch_via_gateway(gateway: str, repos: list[str]) -> list[Item]:
    items: list[Item] = []
    for repo in repos:
        # No Authorization header: the gateway identifies this Sprite
        # and adds the stored credential itself.
        url = f"{gateway}/repos/{repo}/issues?state=open&per_page=50"
        req = urllib.request.Request(
            url, headers={"Accept": "application/vnd.github+json",
                          "User-Agent": "SpriteKeeper/0.1"})
        with urllib.request.urlopen(req, timeout=30) as resp:
            for raw in json.loads(resp.read().decode("utf-8")):
                items.append(Item.from_github(repo, raw))
    return items


def load_demo_items() -> list[Item]:
    raw = json.loads(FIXTURE.read_text(encoding="utf-8"))
    return [Item(**r) for r in raw]


def load_items(repos: list[str]) -> tuple[list[Item], str]:
    """Return (items, source_description). Never raises for demo mode."""
    gateway, how = discover_gateway()
    if gateway and repos:
        try:
            return fetch_via_gateway(gateway, repos), \
                f"Sprites GitHub connector via gateway ({how})"
        except (urllib.error.URLError, ValueError, OSError) as e:
            return load_demo_items(), \
                f"gateway call failed ({e}); fell back to demo data"
    return load_demo_items(), f"demo data ({how})"
