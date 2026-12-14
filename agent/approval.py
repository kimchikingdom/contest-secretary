"""Human-in-the-loop approval gate.

The secretary may *notice*, *plan*, and *draft* on its own. Anything
that changes the outside world — submitting to Kaggle, posting a
comment, applying to a hackathon — must pass this gate first. That
split is the core judgment the hackathon asks for: knowing when to act
and when to wait and ask.

In mock mode the gate is driven by an explicit policy flag so demos are
reproducible; in an interactive run it asks on the terminal. The
default is always "wait": silence is never treated as approval.
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class ApprovalRequest:
    action: str            # e.g. "submit_to_kaggle", "post_comment"
    target: str            # competition / thread the action touches
    summary: str           # what would happen, in one line
    evidence: str          # why the agent believes it is safe/worthwhile
    decision: str = "pending"   # pending | approved | declined | waiting
    decided_by: str = ""

    def to_dict(self) -> dict:
        return {
            "action": self.action,
            "target": self.target,
            "summary": self.summary,
            "evidence": self.evidence,
            "decision": self.decision,
            "decided_by": self.decided_by,
        }


@dataclass
class ApprovalGate:
    """mode: 'wait' (default), 'approve', 'decline', or 'interactive'."""

    mode: str = "wait"
    requests: list[ApprovalRequest] = field(default_factory=list)

    def request(self, action: str, target: str, summary: str,
                evidence: str) -> ApprovalRequest:
        req = ApprovalRequest(action=action, target=target,
                              summary=summary, evidence=evidence)
        if self.mode == "approve":
            req.decision, req.decided_by = "approved", "mock policy: approve"
        elif self.mode == "decline":
            req.decision, req.decided_by = "declined", "mock policy: decline"
        elif self.mode == "interactive":
            print(f"\n[승인 요청] {summary}\n  근거: {evidence}")
            answer = input("  승인하시겠습니까? (y/N) ").strip().lower()
            if answer == "y":
                req.decision, req.decided_by = "approved", "user (interactive)"
            else:
                req.decision, req.decided_by = "declined", "user (interactive)"
        else:  # wait — the safe default
            req.decision, req.decided_by = "waiting", "no approval given; agent waits"
        self.requests.append(req)
        return req
