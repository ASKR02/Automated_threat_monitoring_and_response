"""Shared typing helpers for response/report layers."""

from __future__ import annotations

from typing import Protocol


class FindingLike(Protocol):
    """Minimal protocol expected from threat finding objects."""

    source: str
    threat_type: str
    object_id: str
    severity: str
    score: float
    action: str
    details: str

