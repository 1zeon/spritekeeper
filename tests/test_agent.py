import json
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

from app.agent import Item, Memory, triage, morning_brief, score_item
from app.connector import load_demo_items, discover_gateway

NOW = datetime(2026, 12, 27, tzinfo=timezone.utc)


def mem(tmp):
    return Memory(Path(tmp) / "memory.json")


class TriageTest(unittest.TestCase):
    def test_outage_outranks_typo(self):
        items = load_demo_items()
        ranked = triage(items, mem(tempfile.mkdtemp()), NOW)
        self.assertEqual(ranked[0].item.id, "you/pocket-app#128")
        self.assertGreaterEqual(ranked[0].score, 70)
        self.assertTrue(any("urgent" in r for r in ranked[0].reasons))

    def test_dismissed_items_stay_dismissed_after_reload(self):
        tmp = tempfile.mkdtemp()
        m = mem(tmp); m.dismiss("you/pocket-app#128")
        ranked = triage(load_demo_items(), mem(tmp), NOW)  # fresh load = Sprite wake-up
        self.assertNotIn("you/pocket-app#128", [s.item.id for s in ranked])

    def test_muted_label_and_pinned_repo_change_score(self):
        item = Item(id="a/b#1", repo="a/b", title="Idea", labels=["enhancement"],
                    created_at="2026-12-26T00:00:00Z")
        base = score_item(item, mem(tempfile.mkdtemp()), NOW).score
        m = mem(tempfile.mkdtemp()); m.mute_label("enhancement"); m.pin_repo("a/b")
        adjusted = score_item(item, m, NOW)
        self.assertEqual(adjusted.score, max(0, base - 30 + 15))
        self.assertTrue(any("muted" in r for r in adjusted.reasons))

    def test_brief_is_explainable_and_human_in_the_loop(self):
        brief = morning_brief(triage(load_demo_items(),
                                     mem(tempfile.mkdtemp()), NOW), "1zeon", NOW)
        self.assertIn("Morning brief for 1zeon", brief)
        self.assertIn("Why:", brief)
        self.assertIn("only proposes", brief)

    def test_github_payload_mapping(self):
        raw = {"number": 7, "title": "PR", "labels": [{"name": "bug"}],
               "user": {"login": "octo"}, "comments": 2,
               "created_at": "2026-12-27T00:00:00Z",
               "html_url": "https://example.invalid/7", "pull_request": {}}
        item = Item.from_github("o/r", raw)
        self.assertEqual((item.id, item.kind, item.labels), ("o/r#7", "pull_request", ["bug"]))

    def test_connector_discovery_never_crashes_locally(self):
        gateway, how = discover_gateway()
        self.assertIsInstance(how, str)
        self.assertTrue(gateway is None or gateway.startswith("http"))


if __name__ == "__main__":
    unittest.main()
