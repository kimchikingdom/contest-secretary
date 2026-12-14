"""Optional real-model wiring: LangChain Deep Agents.

The demo runs with zero dependencies in mock mode. When the
`deepagents` package and a model API key are available, this module
builds the same secretary as a Deep Agents graph: the same tools, the
same three subagents, the same approval interrupt before consequential
actions. Nothing here runs unless explicitly requested, so importing
the package never requires an API key.
"""

from __future__ import annotations

import os
from datetime import datetime
from pathlib import Path

from .contest_secretary import load_state
from . import tools

SYSTEM_PROMPT = """\
You are 대회 비서 (Contest Secretary), a personal agent for one person:
a job-seeking AI engineer candidate competing in nine Kaggle
competitions and several hackathons at once.

Standing rules, in priority order:
1. Deadline-imminent work first.
2. Spend daily submission budget only on validated improvements.
3. Never submit to Kaggle, post a comment, or apply to a hackathon
   without explicit approval — draft it and ask.
4. Stay quiet when nothing is due.
5. Every claim in a briefing names its source.
"""


def build_deep_agent(data_dir: Path, model: str = "anthropic:claude-sonnet-4-5"):
    """Build the Deep Agents version. Requires `pip install deepagents`
    and the provider API key in the environment."""
    try:
        from deepagents import create_deep_agent
    except ImportError as exc:  # pragma: no cover - optional dependency
        raise RuntimeError(
            "deepagents is not installed. Run `pip install deepagents` "
            "or use the default mock mode (python3 run_demo.py)."
        ) from exc

    if not (os.environ.get("ANTHROPIC_API_KEY")
            or os.environ.get("OPENAI_API_KEY")):
        raise RuntimeError(
            "No model API key in the environment. Set ANTHROPIC_API_KEY "
            "or OPENAI_API_KEY, or use the default mock mode."
        )

    state = load_state(data_dir)
    now = datetime.now().astimezone()

    def check_deadlines() -> list[dict]:
        """Competition and hackathon deadlines, most urgent first."""
        return tools.check_deadlines(
            state["competitions"], state["hackathons"], now)

    def check_submission_budget() -> list[dict]:
        """Remaining daily submission opportunities per competition."""
        return tools.check_submission_budget(state["competitions"], now)

    def check_daily_routines() -> list[dict]:
        """Time-boxed daily routines and whether they are done."""
        return tools.check_daily_routines(state["profile"], now)

    subagents = [
        {
            "name": "deadline_watcher",
            "description": "Watches competition and hackathon deadlines.",
            "system_prompt": "Report deadlines most urgent first, with sources.",
            "tools": [check_deadlines],
        },
        {
            "name": "budget_tracker",
            "description": "Tracks daily submission budget and scores.",
            "system_prompt": "Report remaining submissions; never suggest "
                             "spending budget without a validated improvement.",
            "tools": [check_submission_budget],
        },
        {
            "name": "community_checker",
            "description": "Checks daily community routines.",
            "system_prompt": "Report overdue routines; draft, never post.",
            "tools": [check_daily_routines],
        },
    ]

    return create_deep_agent(
        model=model,
        tools=[check_deadlines, check_submission_budget, check_daily_routines],
        system_prompt=SYSTEM_PROMPT,
        subagents=subagents,
        # Human-in-the-loop: consequential tools interrupt for approval.
        interrupt_on={"submit_to_kaggle": True, "post_comment": True},
    )
