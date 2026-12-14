"""Planning tool, modelled on the Deep Agents `write_todos` pattern.

The main agent writes an explicit todo list before it acts, then updates
each item's status as work proceeds. Keeping the plan as data (instead of
burying it in a prompt) is what makes a run auditable afterwards: the
execution record shows exactly what the agent intended to do, in order.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum


class TodoStatus(str, Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    SKIPPED = "skipped"


@dataclass
class Todo:
    content: str
    status: TodoStatus = TodoStatus.PENDING
    detail: str = ""

    def to_dict(self) -> dict:
        return {
            "content": self.content,
            "status": self.status.value,
            "detail": self.detail,
        }


@dataclass
class Planner:
    """A minimal write_todos-style planner with a full status history."""

    todos: list[Todo] = field(default_factory=list)
    history: list[dict] = field(default_factory=list)

    def write_todos(self, contents: list[str]) -> list[Todo]:
        self.todos = [Todo(content=c) for c in contents]
        self.history.append(
            {"event": "write_todos", "todos": [t.to_dict() for t in self.todos]}
        )
        return self.todos

    def _set(self, index: int, status: TodoStatus, detail: str = "") -> Todo:
        todo = self.todos[index]
        todo.status = status
        if detail:
            todo.detail = detail
        self.history.append(
            {"event": "todo_update", "index": index, "todo": todo.to_dict()}
        )
        return todo

    def start(self, index: int) -> Todo:
        return self._set(index, TodoStatus.IN_PROGRESS)

    def complete(self, index: int, detail: str = "") -> Todo:
        return self._set(index, TodoStatus.COMPLETED, detail)

    def skip(self, index: int, detail: str = "") -> Todo:
        return self._set(index, TodoStatus.SKIPPED, detail)

    def snapshot(self) -> list[dict]:
        return [t.to_dict() for t in self.todos]
