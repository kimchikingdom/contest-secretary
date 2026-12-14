"""Subagents, following the Deep Agents delegation pattern.

The main agent does not scan everything itself. It delegates three
narrow questions to specialist subagents, each with its own tools and
its own slice of state, and each returns structured findings. This
keeps the main agent's context small and makes every finding traceable
to the subagent and tool that produced it.
"""

from __future__ import annotations

from datetime import datetime

from . import tools


class SubAgent:
    name = "subagent"
    description = ""

    def run(self, state: dict, now: datetime) -> list[dict]:
        raise NotImplementedError


class DeadlineWatcher(SubAgent):
    name = "deadline_watcher"
    description = "Watches competition and hackathon deadlines, most urgent first."

    def run(self, state: dict, now: datetime) -> list[dict]:
        policies = state["profile"].get("policies", {})
        findings = tools.check_deadlines(
            state["competitions"], state["hackathons"], now,
            urgent_days=policies.get("urgent_deadline_days", 3),
            near_days=policies.get("near_deadline_days", 14),
        )
        for f in findings:
            f["subagent"] = self.name
        return findings


class BudgetTracker(SubAgent):
    name = "budget_tracker"
    description = "Tracks remaining daily submission opportunities."

    def run(self, state: dict, now: datetime) -> list[dict]:
        findings = tools.check_submission_budget(state["competitions"], now)
        findings += tools.check_scoreboard(state["competitions"])
        for f in findings:
            f["subagent"] = self.name
        return findings


class CommunityChecker(SubAgent):
    name = "community_checker"
    description = "Checks time-boxed daily routines such as community activity."

    def run(self, state: dict, now: datetime) -> list[dict]:
        findings = tools.check_daily_routines(state["profile"], now)
        for f in findings:
            f["subagent"] = self.name
        return findings


SUBAGENTS: list[SubAgent] = [DeadlineWatcher(), BudgetTracker(), CommunityChecker()]
