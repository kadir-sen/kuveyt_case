from __future__ import annotations

from collections.abc import Iterable


def normalize_text(value: str) -> str:
    return " ".join(value.lower().strip().split())


def normalize_list(values: Iterable[str]) -> list[str]:
    return [normalize_text(value) for value in values if value]


def combine_text(parts: Iterable[str | list[str] | dict]) -> str:
    chunks: list[str] = []
    for part in parts:
        if isinstance(part, str):
            chunks.append(part)
        elif isinstance(part, list):
            chunks.extend(str(item) for item in part)
        elif isinstance(part, dict):
            chunks.extend(f"{key} {value}" for key, value in part.items())
    return "\n".join(chunks)
