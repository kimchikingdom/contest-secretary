"""Smoke tests for the Contest Secretary (stdlib unittest, no deps).

Run: python3 -m unittest discover -s tests -v
"""

import sys
import unittest
from datetime import datetime, timezone, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from agent import ContestSecretary, load_state  # noqa: E402
from agent.approval import ApprovalGate  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
KST = timezone(timedelta(hours=9))


class SecretaryTest(unittest.TestCase):
    def setUp(self):
        self.state = load_state(ROOT / "data")

    def test_morning_briefing_catches_urgent_deadline(self):
        sec = ContestSecretary(self.state)
        result = sec.run("morning_briefing",
                         datetime(2026, 12, 14, 9, 0, tzinfo=KST))
        checklist = "\n".join(result["trace"]["checklist"])
        self.assertIn("Enveda", checklist)
        # Deadline-first: Enveda (closes Dec 15) leads the checklist.
        self.assertTrue(result["trace"]["checklist"][0].startswith("Enveda"))

    def test_agent_waits_without_approval(self):
        sec = ContestSecretary(self.state, approval_mode="wait")
        result = sec.run(
            "approval_request",
            datetime(2026, 12, 14, 15, 0, tzinfo=KST),
            improvement={"competition_id": "santa-2026",
                         "description": "validated merge"},
        )
        reqs = result["trace"]["approval_requests"]
        self.assertTrue(any(r["action"] == "submit_to_kaggle"
                            and r["decision"] == "waiting" for r in reqs))
        self.assertEqual(result["trace"]["actions_taken"], [])

    def test_agent_acts_after_approval(self):
        sec = ContestSecretary(self.state, approval_mode="approve")
        result = sec.run(
            "approval_request",
            datetime(2026, 12, 14, 15, 0, tzinfo=KST),
            improvement={"competition_id": "santa-2026",
                         "description": "validated merge"},
        )
        self.assertTrue(result["trace"]["actions_taken"])

    def test_agent_respects_rejection(self):
        sec = ContestSecretary(self.state, approval_mode="decline")
        result = sec.run(
            "approval_request",
            datetime(2026, 12, 14, 15, 0, tzinfo=KST),
            improvement={"competition_id": "santa-2026",
                         "description": "validated merge"},
        )
        trace = result["trace"]
        self.assertTrue(any(r["decision"] == "declined"
                            for r in trace["approval_requests"]))
        self.assertEqual(trace["actions_taken"], [])
        self.assertEqual(trace["actions_waiting"], [])
        self.assertTrue(trace["actions_declined"])
        self.assertIn("다시 묻지 않습니다", result["briefing_md"])

    def test_quiet_day_stays_quiet(self):
        import copy
        state = copy.deepcopy(self.state)
        for routine in state["profile"]["daily_routines"]:
            routine["done_today"] = True
        sec = ContestSecretary(state)
        result = sec.run("quiet_day",
                         datetime(2027, 4, 1, 9, 0, tzinfo=KST))
        self.assertTrue(result["trace"]["quiet"])
        self.assertEqual(result["trace"]["checklist"], [])
        self.assertEqual(result["trace"]["approval_requests"], [])

    def test_approval_gate_default_is_wait(self):
        gate = ApprovalGate()
        req = gate.request("submit_to_kaggle", "santa-2026", "s", "e")
        self.assertEqual(req.decision, "waiting")


if __name__ == "__main__":
    unittest.main()
