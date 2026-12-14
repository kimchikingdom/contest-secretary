"""Deterministic mock model.

The real deployment drives the same planner/tools/subagents with a
LangChain Deep Agents model. For the hackathon demo — and for anyone
reviewing this repo without an API key — this rule-based stand-in makes
the *decisions* a model would make: what to plan, what to prioritise,
when to stay quiet, and when to ask for approval. It is deliberately
transparent: every decision below is a readable rule, not a black box.

Rules encode the user's standing instructions:
  * deadline-imminent work first;
  * spend daily submission budget only on validated improvements;
  * never submit or post without approval;
  * stay quiet when nothing is due.
"""

from __future__ import annotations


class MockModel:
    name = "mock-rule-based (no API key)"

    def plan(self, scenario: str) -> list[str]:
        base = [
            "마감이 임박한 대회·해커톤부터 확인한다 (deadline_watcher)",
            "오늘 남은 제출 기회와 현재 점수·순위를 확인한다 (budget_tracker)",
            "오늘의 정기 작업(커뮤니티 활동 등)을 확인한다 (community_checker)",
            "우선순위가 정해진 오늘의 체크리스트를 만든다",
            "외부로 나가는 행동(제출·게시)은 승인 게이트를 거친다",
        ]
        if scenario == "quiet_day":
            return base[:3] + ["할 일이 없으면 조용히 종료한다"]
        if scenario == "approval_request":
            return base + ["검증된 개선 제출안을 승인 요청으로 올린다"]
        if scenario == "weekly_review":
            return base[:3] + [
                "이번 주 점수·순위 변화를 요약한다",
                "다음 주 마감과 준비물을 정리한다",
            ]
        return base

    def prioritise(self, deadline_findings: list[dict]) -> list[dict]:
        """Urgent first, then near; closed items drop out entirely."""
        rank = {"urgent": 0, "near": 1, "later": 2, "closed": 3}
        live = [f for f in deadline_findings if f["level"] != "closed"]
        return sorted(live, key=lambda f: (rank[f["level"]], f["days_left"]))

    def checklist_line(self, finding: dict, budget: dict | None) -> str:
        days = finding["days_left"]
        if days < 1:
            when = f"마감까지 {days * 24:.0f}시간"
        elif days < 2:
            when = "내일 마감"
        else:
            when = f"D-{int(days)}"
        line = f"{finding['name']} — {when}"
        if finding["kind"] == "hackathon_deadline" and finding.get("missing"):
            line += f" · 부족한 것: {', '.join(finding['missing'])}"
        if budget is not None:
            line += f" · 오늘 제출 {budget['remaining_today']}회 남음"
        return line

    def should_stay_quiet(self, deadline_findings: list[dict],
                          routine_findings: list[dict]) -> bool:
        """Quiet when nothing is urgent/near and no routine is outstanding."""
        pressing = [f for f in deadline_findings
                    if f["level"] in ("urgent", "near")]
        outstanding = [f for f in routine_findings if f["state"] != "done"]
        return not pressing and not outstanding
