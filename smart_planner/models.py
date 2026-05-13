"""Dataclasses shared by generation, runtime, backlog and logging."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class Block:
    start: str
    end: str
    name: str
    category: str
    note: str = ""
    fixed: bool = False
    extendable: bool = True
    priority: int = 3
    energy: str = "medium"
    project: str | None = None


@dataclass
class RuntimeBlock:
    source: Block
    start_dt: datetime
    end_dt: datetime
    started_notified: bool = False
    pre_end_notified: bool = False
    status: str = "pending"

    @property
    def name(self) -> str:
        return self.source.name

    @property
    def category(self) -> str:
        return self.source.category

    @property
    def note(self) -> str:
        return self.source.note

    @property
    def fixed(self) -> bool:
        return self.source.fixed

    @property
    def extendable(self) -> bool:
        return self.source.extendable

    @property
    def priority(self) -> int:
        return self.source.priority

    @property
    def energy(self) -> str:
        return self.source.energy

    @property
    def project(self) -> str | None:
        return self.source.project

    @property
    def start(self) -> str:
        return self.start_dt.strftime("%H:%M")

    @property
    def end(self) -> str:
        return self.end_dt.strftime("%H:%M")

    @property
    def duration_minutes(self) -> int:
        return int((self.end_dt - self.start_dt).total_seconds() // 60)


@dataclass
class BacklogItem:
    name: str
    category: str
    project: str | None
    estimated_minutes: int
    original_day: str
    reason: str
    created_at: str
