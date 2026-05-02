from __future__ import annotations

import copy
import re
from typing import Any


SENSITIVE_KEYS = {
    "name",
    "full_name",
    "first_name",
    "last_name",
    "phone",
    "mobile",
    "email",
    "address",
    "street",
    "dob",
    "date_of_birth",
    "aadhaar",
    "ssn",
    "passport",
    "national_id",
    "insurance",
    "payment",
    "emergency_contact",
    "device_id",
    "token",
}

EMAIL_RE = re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.-]+\b")
PHONE_RE = re.compile(r"(?<!\d)(?:\+?\d[\d\s().-]{7,}\d)(?!\d)")
ID_RE = re.compile(r"\b(?:aadhaar|ssn|passport|national id|pan)\b", re.IGNORECASE)


def sanitize_for_llm(payload: dict[str, Any]) -> dict[str, Any]:
    removed: list[str] = []

    def clean(value: Any, path: str = "") -> Any:
        if isinstance(value, dict):
            output: dict[str, Any] = {}
            for key, child in value.items():
                key_lower = key.lower()
                child_path = f"{path}.{key}" if path else key
                if key_lower in SENSITIVE_KEYS or any(sensitive in key_lower for sensitive in SENSITIVE_KEYS):
                    removed.append(child_path)
                    continue
                cleaned = clean(child, child_path)
                if cleaned is not None:
                    output[key] = cleaned
            return output
        if isinstance(value, list):
            return [item for item in (clean(item, path) for item in value) if item is not None]
        if isinstance(value, str):
            masked = EMAIL_RE.sub("[removed_email]", value)
            masked = PHONE_RE.sub("[removed_phone]", masked)
            if ID_RE.search(masked):
                removed.append(path or "free_text_identifier")
                return None
            return masked
        return copy.deepcopy(value)

    return {
        "user_context_sanitized": clean(payload),
        "removed_fields": sorted(set(removed)),
        "notes": ["Direct identifiers are removed or masked before model calls."],
    }
