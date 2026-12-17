"""대회 비서 (Contest Secretary) — main agent.

A Deep Agents-style personal agent for one person: a job-seeking AI
engineer candidate who competes in nine Kaggle competitions and
several hackathons at the same time.

Loop (mirrors Deep Agents):
  1. write_todos   — plan explicitly before acting
  2. delegate      — specialist subagents gather findings in parallel
                     slices of state (deadlines / budget / routines)
  3. synthesise    — one prioritised checklist, deadline-first
  4. approval gate — anything that touches the outside world waits
                     for the user's approval; otherwise the agent
                     stays quiet

The model is pluggable: MockModel (default, no API key) or a real
LangChain Deep Agents model via deepagents_adapter.py.
"""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

from .approval import ApprovalGate
from .mock_llm import MockModel
from .planner import Planner
from .subagents import SUBAGENTS
from . import tools


def load_state(data_dir: Path) -> dict:
    competitions = json.loads(
        (data_dir / "competitions_sample.json").read_text(encoding="utf-8")
    )["competitions"]
    hackathons = json.loads(
        (data_dir / "hackathons_sample.json").read_text(encoding="utf-8")
    )["hackathons"]
    profile = json.loads(
        (data_dir / "user_profile_sample.json").read_text(encoding="utf-8")
    )
    return {"competitions": competitions, "hackathons": hackathons,
            "profile": profile}


class ContestSecretary:
    def __init__(self, state: dict, model=None, approval_mode: str = "wait"):
        self.state = state
        self.model = model or MockModel()
        self.gate = ApprovalGate(mode=approval_mode)
        self.planner = Planner()

    # -- one full run -------------------------------------------------
    def run(self, scenario: str, now: datetime,
            improvement: dict | None = None) -> dict:
        """Execute one scenario; return {trace, briefing_md}.

        improvement: {"competition_id": ..., "description": ...} for the
        approval_request scenario — a validated improvement the agent
        wants permission to submit.
        """
        plan = self.planner.write_todos(self.model.plan(scenario))
        findings: dict[str, list[dict]] = {}

        # Delegate: each subagent sees the same state, answers one question.
        for idx, subagent in enumerate(SUBAGENTS):
            if idx < len(plan):
                self.planner.start(idx)
            findings[subagent.name] = subagent.run(self.state, now)
            if idx < len(plan):
                self.planner.complete(
                    idx, f"{subagent.name}: {len(findings[subagent.name])}건 확인"
                )

        deadlines = findings["deadline_watcher"]
        budgets = {f["id"]: f for f in findings["budget_tracker"]
                   if f["kind"] == "submission_budget"}
        routines = findings["community_checker"]
        prioritised = self.model.prioritise(deadlines)
        quiet = self.model.should_stay_quiet(deadlines, routines)

        checklist: list[str] = []
        actions_taken: list[str] = []
        actions_waiting: list[str] = []
        actions_declined: list[str] = []

        if quiet and scenario == "quiet_day":
            actions_taken.append(
                "마감 임박 항목도, 남은 정기 작업도 없어 조용히 종료했습니다."
            )
            if len(plan) > 3:
                self.planner.complete(3, "quiet: nothing due")
        else:
            for finding in prioritised:
                if finding["level"] in ("urgent", "near"):
                    checklist.append(
                        self.model.checklist_line(
                            finding, budgets.get(finding["id"])
                        )
                    )
            for routine in routines:
                if routine["state"] == "overdue":
                    checklist.append(
                        f"{routine['name']} — {routine['due_time']} 지남, 아직 안 됨"
                    )
                elif routine["state"] == "due_today":
                    checklist.append(
                        f"{routine['name']} — 오늘 {routine['due_time']}까지"
                    )
            if len(plan) > 3:
                self.planner.complete(3, f"체크리스트 {len(checklist)}건")

            # Consequential actions go through the approval gate.
            gate_idx = 4 if len(plan) > 4 else None
            if gate_idx is not None:
                self.planner.start(gate_idx)

            overdue_routines = [r for r in routines if r["state"] == "overdue"]
            for routine in overdue_routines:
                req = self.gate.request(
                    action="post_comment",
                    target=routine["id"],
                    summary=f"{routine['name']} 댓글 초안을 게시할까요?",
                    evidence=(
                        f"정기 작업이 {routine['due_time']}를 넘겼고 아직 "
                        "완료되지 않았습니다. 게시 전 승인이 필요합니다."
                    ),
                )
                if req.decision == "approved":
                    actions_taken.append(f"승인됨: {req.summary}")
                elif req.decision == "declined":
                    actions_declined.append(
                        f"거절됨: {req.summary} — 게시하지 않고, "
                        "같은 요청을 다시 묻지 않습니다."
                    )
                else:
                    actions_waiting.append(
                        f"대기 중: {req.summary} (결정: {req.decision})"
                    )

            if improvement:
                comp = next(
                    c for c in self.state["competitions"]
                    if c["id"] == improvement["competition_id"]
                )
                note = tools.draft_submission_note(
                    comp, improvement["description"]
                )
                req = self.gate.request(
                    action="submit_to_kaggle",
                    target=comp["id"],
                    summary=(
                        f"{comp['name']}에 검증된 개선을 제출할까요? "
                        f"({improvement['description']})"
                    ),
                    evidence=(
                        "로컬 검증을 통과한 개선이며, 오늘 제출 기회가 "
                        f"{budgets[comp['id']]['remaining_today']}회 남아 "
                        "있습니다. 제출은 승인 후에만 합니다."
                    ),
                )
                if req.decision == "approved":
                    actions_taken.append(
                        f"승인됨: {comp['name']} 제출 (초안: {note['draft']})"
                    )
                elif req.decision == "declined":
                    actions_declined.append(
                        f"거절됨: {comp['name']} 제출 — 제출하지 않고 "
                        "취소했으며, 같은 개선을 다시 묻지 않습니다."
                    )
                else:
                    actions_waiting.append(
                        f"대기 중: {comp['name']} 제출 — 승인이 없어 "
                        "제출하지 않고 기다립니다."
                    )
                if len(plan) > 5:
                    self.planner.complete(5, f"승인 결정: {req.decision}")

            if gate_idx is not None:
                self.planner.complete(
                    gate_idx,
                    f"승인 요청 {len(self.gate.requests)}건 처리",
                )

        trace = {
            "scenario": scenario,
            "run_at": now.isoformat(),
            "model": self.model.name,
            "plan": self.planner.snapshot(),
            "plan_history": self.planner.history,
            "findings": findings,
            "checklist": checklist,
            "quiet": quiet and scenario == "quiet_day",
            "approval_requests": [r.to_dict() for r in self.gate.requests],
            "actions_taken": actions_taken,
            "actions_waiting": actions_waiting,
            "actions_declined": actions_declined,
        }
        briefing = self._render_briefing(scenario, now, trace)
        return {"trace": trace, "briefing_md": briefing}

    # -- human-readable record ---------------------------------------
    def _render_briefing(self, scenario: str, now: datetime,
                         trace: dict) -> str:
        lines = [
            f"# 대회 비서 실행 기록 — {scenario}",
            "",
            f"- 실행 시각(샘플 시계): {now.isoformat()}",
            f"- 모델: {trace['model']}",
            "",
            "## 계획 (write_todos)",
        ]
        for todo in trace["plan"]:
            lines.append(f"- [{todo['status']}] {todo['content']}"
                         + (f" — {todo['detail']}" if todo["detail"] else ""))
        lines += ["", "## 오늘의 체크리스트 (마감 임박 순)"]
        if trace["checklist"]:
            lines += [f"{i}. {item}"
                      for i, item in enumerate(trace["checklist"], 1)]
        else:
            lines.append("- (없음 — 조용히 종료)")
        lines += ["", "## 승인 게이트"]
        if trace["approval_requests"]:
            for req in trace["approval_requests"]:
                lines.append(
                    f"- {req['action']} → {req['target']}: {req['summary']}"
                )
                lines.append(f"  - 근거: {req['evidence']}")
                lines.append(
                    f"  - 결정: {req['decision']} ({req['decided_by']})"
                )
        else:
            lines.append("- 승인 요청 없음")
        lines += ["", "## 실행한 것 / 기다리는 것"]
        lines += [f"- 실행: {a}" for a in trace["actions_taken"]]
        lines += [f"- 대기: {a}" for a in trace["actions_waiting"]]
        lines += [f"- 거절: {a}" for a in trace.get("actions_declined", [])]
        if (not trace["actions_taken"] and not trace["actions_waiting"]
                and not trace.get("actions_declined")):
            lines.append("- 없음")
        lines += [
            "",
            "## 출처",
            "- 대회 마감·점수: data/competitions_sample.json",
            "- 해커톤 마감: data/hackathons_sample.json",
            "- 정기 작업·정책: data/user_profile_sample.json",
            "",
        ]
        return "\n".join(lines)
