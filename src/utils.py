from __future__ import annotations


def split_csv(value: str | None) -> list[str]:
    if not value:
        return []
    return [item.strip() for item in value.split(",") if item.strip()]


def clamp_score(value: float) -> int:
    return max(0, min(100, round(value)))


def compact_unknown(value: object) -> object:
    return None if value in ("", "unknown", "Unknown") else value
