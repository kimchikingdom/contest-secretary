#!/usr/bin/env python3
"""대회 비서 (Contest Secretary) — demo runner.

Runs one scenario against the sample data and writes an execution
record (JSON trace + Markdown briefing) under runs/. No API key needed:
the default mock model makes the same planning/prioritisation/approval
decisions deterministically.

Examples:
  python3 run_demo.py --scenario morning_briefing
  python3 run_demo.py --scenario deadline_alert
  python3 run_demo.py --scenario approval_request          # agent waits
  python3 run_demo.py --scenario approval_request --approve
  python3 run_demo.py --scenario approval_request --decline  # rejected: cancelled, not re-asked
  python3 run_demo.py --scenario quiet_day
  python3 run_demo.py --scenario weekly_review
  python3 run_demo.py --all                                # all seven records
"""

from __future__ import annotations

import argparse
import copy
from datetime import datetime, timezone, timedelta
from pathlib import Path

from agent import ContestSecretary, load_state
from agent.trace import write_record

ROOT = Path(__file__).resolve().parent
KST = timezone(timedelta(hours=9))

# Each scenario pins its own sample clock so runs are reproducible.
SCENARIOS = {
    "morning_briefing": {
        "now": datetime(2026, 12, 14, 9, 0, tzinfo=KST),
        "description": "아침 브리핑: Enveda 마감 임박을 잡아내는 순간",
    },
    "deadline_alert": {
        "now": datetime(2026, 12, 14, 12, 30, tzinfo=KST),
        "description": "11시 정기 작업이 지났을 때: 게시 전 승인을 요청하고 기다림",
    },
    "approval_request": {
        "now": datetime(2026, 12, 14, 15, 0, tzinfo=KST),
        "description": "검증된 개선 제출안: 승인 없이는 제출하지 않고 기다리는 순간",
        "improvement": {
            "competition_id": "santa-2026",
            "description": "퍼즐별 최단 프로그램 병합으로 124,502 → 124,310 (로컬 replay 검증 완료)",
        },
    },
    "weekly_review": {
        "now": datetime(2026, 12, 14, 18, 0, tzinfo=KST),
        "description": "주간 리뷰: 점수·순위와 다음 주 마감 정리",
    },
    "quiet_day": {
        "now": datetime(2027, 4, 1, 9, 0, tzinfo=KST),
        "description": "할 일이 없는 날: 조용히 종료하는 판단",
        "routine_done": True,
    },
}


def run_scenario(name: str, approval_mode: str = "wait") -> tuple[Path, Path]:
    cfg = SCENARIOS[name]
    state = load_state(ROOT / "data")
    if cfg.get("routine_done"):
        state = copy.deepcopy(state)
        for routine in state["profile"]["daily_routines"]:
            routine["done_today"] = True
    secretary = ContestSecretary(state, approval_mode=approval_mode)
    result = secretary.run(
        scenario=name,
        now=cfg["now"],
        improvement=cfg.get("improvement"),
    )
    stamp = cfg["now"].strftime("%Y%m%d_%H%M")
    suffix = {"approve": "_approved", "decline": "_declined"}.get(
        approval_mode, "")
    json_path, md_path = write_record(
        ROOT / "runs", stamp, name + suffix,
        result["trace"], result["briefing_md"],
    )
    print(result["briefing_md"])
    print(f"[기록] {json_path.relative_to(ROOT)}")
    print(f"[기록] {md_path.relative_to(ROOT)}")
    return json_path, md_path


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scenario", choices=sorted(SCENARIOS),
                        default="morning_briefing")
    parser.add_argument("--approve", action="store_true",
                        help="mock policy: approve consequential actions")
    parser.add_argument("--decline", action="store_true",
                        help="mock policy: decline consequential actions "
                             "(cancelled and never re-asked)")
    parser.add_argument("--interactive", action="store_true",
                        help="ask for approval on the terminal")
    parser.add_argument("--all", action="store_true",
                        help="run every scenario (approval_request three times: "
                             "waiting, approved, then declined)")
    args = parser.parse_args()

    if args.all:
        for name in SCENARIOS:
            print(f"\n{'=' * 70}\n# {name}: {SCENARIOS[name]['description']}\n")
            run_scenario(name)
        print(f"\n{'=' * 70}\n# approval_request (approved)\n")
        run_scenario("approval_request", approval_mode="approve")
        print(f"\n{'=' * 70}\n# approval_request (declined)\n")
        run_scenario("approval_request", approval_mode="decline")
        return

    mode = "approve" if args.approve else (
        "decline" if args.decline else (
            "interactive" if args.interactive else "wait"))
    run_scenario(args.scenario, approval_mode=mode)


if __name__ == "__main__":
    main()
