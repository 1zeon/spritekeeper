"""Core triage agent: explainable scoring, persistent memory, morning brief.

Design principles (why this is a *personal* agent, not a dashboard):
- It remembers *your* preferences on the Sprite's persistent disk
  (muted labels, pinned repos, approved/dismissed items) and applies
  them on every wake-up.
- Every score is explainable: each point comes with a human reason.
- Human-in-the-loop: it only *proposes* actions. It never posts,
  closes, or labels anything on GitHub by itself.
"""
from __future__ import annotations

import json
import os
import re
from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone
from pathlib import Path

URGENT_WORDS = ("outage", "down", "security", "vulnerability", "cve",
                "data loss", "crash", "broken", "regression", "urgent",
                "blocker", "production")
QUESTION_WORDS = ("how do", "how to", "question", "help", "docs")


@dataclass
class Item:
    id: str
    repo: str
    title: str
    kind: str = "issue"            # issue | pull_request
    labels: list = field(default_factory=list)
    author: str = ""
    comments: int = 0
    created_at: str = ""           # ISO-8601
    url: str = ""
    body: str = ""

    @classmethod
    def from_github(cls, repo: str, raw: dict) -> "Item":
        return cls(
            id=f"{repo}#{raw.get('number')}",
            repo=repo,
            title=raw.get("title", ""),
            kind="pull_request" if "pull_request" in raw else "issue",
            labels=[l.get("name", "") if isinstance(l, dict) else str(l)
                    for l in raw.get("labels", [])],
            author=(raw.get("user") or {}).get("login", ""),
            comments=int(raw.get("comments", 0) or 0),
            created_at=raw.get("created_at", ""),
            url=raw.get("html_url", ""),
            body=(raw.get("body") or "")[:2000],
        )


@dataclass
class Scored:
    item: Item
    score: int
    reasons: list
    suggested_action: str

    def to_dict(self):
        d = asdict(self.item)
        d.update(score=self.score, reasons=self.reasons,
                 suggested_action=self.suggested_action)
        return d


class Memory:
    """Persistent personal memory stored on the Sprite disk."""

    def __init__(self, path: str | Path):
        self.path = Path(path)
        self.data = {"muted_labels": [], "pinned_repos": [],
                     "dismissed": [], "approved": [], "notes": []}
        if self.path.exists():
            try:
                saved = json.loads(self.path.read_text(encoding="utf-8"))
                if isinstance(saved, dict):
                    self.data.update(saved)
            except (ValueError, OSError):
                pass  # corrupt memory must never crash the agent

    def save(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.path.with_suffix(".tmp")
        tmp.write_text(json.dumps(self.data, indent=2, ensure_ascii=False),
                       encoding="utf-8")
        os.replace(tmp, self.path)

    def dismiss(self, item_id: str):
        if item_id not in self.data["dismissed"]:
            self.data["dismissed"].append(item_id)
        self.save()

    def approve(self, item_id: str):
        if item_id not in self.data["approved"]:
            self.data["approved"].append(item_id)
        self.save()

    def mute_label(self, label: str):
        if label not in self.data["muted_labels"]:
            self.data["muted_labels"].append(label)
        self.save()

    def pin_repo(self, repo: str):
        if repo not in self.data["pinned_repos"]:
            self.data["pinned_repos"].append(repo)
        self.save()


def _age_days(created_at: str, now: datetime) -> float:
    try:
        dt = datetime.fromisoformat(created_at.replace("Z", "+00:00"))
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return max(0.0, (now - dt).total_seconds() / 86400)
    except (ValueError, AttributeError):
        return 0.0


def score_item(item: Item, memory: Memory, now: datetime | None = None) -> Scored:
    now = now or datetime.now(timezone.utc)
    score, reasons = 10, ["base priority"]
    text = f"{item.title}\n{item.body}".lower()
    labels = [l.lower() for l in item.labels]

    def urgent_hits(s: str):
        # Word-boundary stems, so "Markdown" does not match "down"
        # while "crashes" still matches "crash".
        return [w for w in URGENT_WORDS
                if re.search(r"\b" + re.escape(w), s.lower())]

    hits = urgent_hits(item.title)
    if hits:
        score += 35
        reasons.append(f"urgent language: {', '.join(hits[:3])} (+35)")
    elif urgent_hits(item.body):
        hits = urgent_hits(item.body)
        score += 15
        reasons.append(f"urgent language in body: {', '.join(hits[:3])} (+15)")
    if any(l in labels for l in ("bug", "security", "critical", "p0", "blocker")):
        score += 25
        reasons.append("high-severity label (+25)")
    if item.kind == "pull_request":
        score += 12
        reasons.append("pull request waiting for review (+12)")
    if item.comments >= 10:
        score += 15
        reasons.append(f"active discussion, {item.comments} comments (+15)")
    elif item.comments >= 3:
        score += 7
        reasons.append(f"{item.comments} comments (+7)")
    age = _age_days(item.created_at, now)
    if age >= 14:
        score += 10
        reasons.append(f"waiting {int(age)} days (+10)")
    elif age >= 3:
        score += 5
        reasons.append(f"waiting {int(age)} days (+5)")
    if item.repo in memory.data["pinned_repos"]:
        score += 15
        reasons.append("repo you pinned (+15)")
    muted = [l for l in labels if l in
             [m.lower() for m in memory.data["muted_labels"]]]
    if muted:
        score -= 30
        reasons.append(f"label you muted: {', '.join(muted)} (-30)")
    if any(w in text for w in QUESTION_WORDS) and not hits:
        score -= 8
        reasons.append("looks like a support question (-8)")

    score = max(0, min(100, score))
    if score >= 70:
        action = "Reply today — this is likely blocking someone."
    elif score >= 45:
        action = "Review and label, or assign an owner."
    elif score >= 25:
        action = "Skim when you have a spare ten minutes."
    else:
        action = "Safe to batch into a weekly cleanup."
    return Scored(item=item, score=score, reasons=reasons,
                  suggested_action=action)


def triage(items: list[Item], memory: Memory,
           now: datetime | None = None) -> list[Scored]:
    dismissed = set(memory.data["dismissed"])
    scored = [score_item(i, memory, now) for i in items if i.id not in dismissed]
    return sorted(scored, key=lambda s: (-s.score, s.item.id))


def morning_brief(scored: list[Scored], owner: str = "friend",
                  now: datetime | None = None) -> str:
    now = now or datetime.now(timezone.utc)
    top = scored[:5]
    lines = [f"# ☀️ Morning brief for {owner}",
             f"_{now.strftime('%Y-%m-%d')} · {len(scored)} open items triaged "
             f"by SpriteKeeper on your Sprite_", ""]
    if not top:
        lines.append("All quiet. Nothing needs you today. 🎉")
        return "\n".join(lines)
    lines.append("## Needs you first")
    for s in top:
        lines.append(f"- **[{s.score}] {s.item.title}** "
                     f"({s.item.id}, {s.item.kind.replace('_', ' ')})")
        lines.append(f"  - Why: {'; '.join(s.reasons[1:]) or 'routine'}")
        lines.append(f"  - Suggested: {s.suggested_action}")
        if s.item.url:
            lines.append(f"  - {s.item.url}")
    rest = len(scored) - len(top)
    lines += ["", f"_{rest} lower-priority item(s) are queued in the "
                  f"dashboard. Nothing was posted or changed on GitHub — "
                  f"SpriteKeeper only proposes, you decide._"]
    return "\n".join(lines)
