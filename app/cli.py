"""CLI: python3 -m app.cli [demo|brief|connector]"""
import os
import sys

from .agent import Memory, triage, morning_brief
from .connector import load_items, discover_gateway
from .server import MEMORY_PATH, REPOS, OWNER


def main(argv=None):
    cmd = (argv or sys.argv[1:] or ["brief"])[0]
    if cmd == "connector":
        gateway, how = discover_gateway()
        print(f"GitHub connector connected: {bool(gateway)}")
        print(f"Discovery: {how}")
        if gateway:
            print(f"Gateway base URL: {gateway}")
        return 0
    items, source = load_items(REPOS)
    scored = triage(items, Memory(MEMORY_PATH))
    print(f"Source: {source}\n")
    if cmd == "demo":
        for s in scored:
            print(f"[{s.score:3d}] {s.item.id}  {s.item.title}")
            print(f"      why: {'; '.join(s.reasons[1:]) or 'routine'}")
            print(f"      -> {s.suggested_action}")
    else:
        print(morning_brief(scored, OWNER))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
