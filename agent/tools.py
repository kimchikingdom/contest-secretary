"""Tools the Contest Secretary can call.

Every tool is a pure function over the loaded sample state plus an
explicit `now`, so a run is fully reproducible: same data + same clock
=> same findings. Each finding carries its `source` so the briefing can
show where every claim came from (control & traceability).

In production these same tool signatures would be backed by the Kaggle
API, the Builder Center thread, and a calendar; the agent logic above
them does not change.
"""

from __future__ import annotations

from datetime import datetime


def _parse(ts: str) -> datetime:
    return datetime.fromisoformat(ts)


def days_until(deadline: str, now: datetime) -> float:
    return (_parse(deadline) - now).total_seconds() / 86400.0


def check_deadlines(competitions: list[dict], hackathons: list[dict],
                    now: datetime, urgent_days: int = 3,
                    near_days: int = 14) -> list[dict]:
    """Deadline findings, most urgent first (the user's standing rule)."""
    findings = []
    for comp in competitions:
        d = days_until(comp["deadline"], now)
        if d < 0:
            level = "closed"
        elif d <= urgent_days:
            level = "urgent"
        elif d <= near_days:
            level = "near"
        else:
            level = "later"
        findings.append({
            "kind": "competition_deadline",
            "id": comp["id"],
            "name": comp["name"],
            "deadline": comp["deadline"],
            "days_left": round(d, 2),
            "level": level,
            "status": comp["status"],
            "source": "competitions_sample.json",
        })
    for hack in hackathons:
        d = days_until(hack["deadline"], now)
        if d < 0:
            level = "closed"
        elif d <= urgent_days:
            level = "urgent"
        elif d <= near_days:
            level = "near"
        else:
            level = "later"
        findings.append({
            "kind": "hackathon_deadline",
            "id": hack["id"],
            "name": hack["name"],
            "deadline": hack["deadline"],
            "days_left": round(d, 2),
            "level": level,
            "status": hack["status"],
            "missing": hack.get("missing", []),
            "source": "hackathons_sample.json",
        })
    findings.sort(key=lambda f: f["days_left"])
    return findings


def check_submission_budget(competitions: list[dict], now: datetime) -> list[dict]:
    """Remaining daily submission opportunities per competition.

    Daily limits refresh every day, so unused budget is a perishable
    resource — but the standing rule is to spend it only on validated
    improvements, never to fill quota with repeat submissions.
    """
    findings = []
    for comp in competitions:
        if days_until(comp["deadline"], now) < 0:
            continue
        remaining = comp["daily_submission_limit"] - comp["submissions_used_today"]
        findings.append({
            "kind": "submission_budget",
            "id": comp["id"],
            "name": comp["name"],
            "daily_limit": comp["daily_submission_limit"],
            "used_today": comp["submissions_used_today"],
            "remaining_today": remaining,
            "source": "competitions_sample.json",
        })
    return findings


def check_scoreboard(competitions: list[dict]) -> list[dict]:
    """Current best score / rank snapshot, with percentile where known."""
    findings = []
    for comp in competitions:
        percentile = None
        if comp.get("rank") and comp.get("total_teams"):
            percentile = round(100.0 * comp["rank"] / comp["total_teams"], 1)
        findings.append({
            "kind": "scoreboard",
            "id": comp["id"],
            "name": comp["name"],
            "best_score": comp["best_score"],
            "score_direction": comp["score_direction"],
            "rank": comp.get("rank"),
            "total_teams": comp.get("total_teams"),
            "top_percentile": percentile,
            "status": comp["status"],
            "source": "competitions_sample.json",
        })
    return findings


def check_daily_routines(profile: dict, now: datetime) -> list[dict]:
    """Time-boxed daily routines (e.g. community activity by 11:00)."""
    findings = []
    for routine in profile.get("daily_routines", []):
        due_h, due_m = (int(x) for x in routine["due_time"].split(":"))
        due = now.replace(hour=due_h, minute=due_m, second=0, microsecond=0)
        if routine.get("done_today"):
            state = "done"
        elif now >= due:
            state = "overdue"
        else:
            state = "due_today"
        findings.append({
            "kind": "daily_routine",
            "id": routine["id"],
            "name": routine["name"],
            "due_time": routine["due_time"],
            "state": state,
            "note": routine.get("note", ""),
            "source": "user_profile_sample.json",
        })
    return findings


def draft_submission_note(comp: dict, improvement: str) -> dict:
    """Draft (never send) a submission note for a validated improvement."""
    return {
        "kind": "draft_submission_note",
        "id": comp["id"],
        "name": comp["name"],
        "draft": (
            f"[{comp['name']}] Validated improvement ready: {improvement}. "
            f"Current best: {comp['best_score']} "
            f"(rank {comp.get('rank')}/{comp.get('total_teams')}). "
            "Awaiting approval before submitting."
        ),
        "source": "agent draft — not submitted",
    }
