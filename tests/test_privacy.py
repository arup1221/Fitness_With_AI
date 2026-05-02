from src.privacy import sanitize_for_llm


def test_sanitizer_removes_identity_fields() -> None:
    result = sanitize_for_llm(
        {
            "name": "Alex Person",
            "email": "alex@example.com",
            "phone": "+1 555 123 4567",
            "body_profile": {"age": 30, "weight_kg": 70},
            "notes": "Reach me at test@example.com",
        }
    )
    sanitized = result["user_context_sanitized"]
    assert "name" not in sanitized
    assert "email" not in sanitized
    assert "phone" not in sanitized
    assert sanitized["body_profile"]["age"] == 30
    assert "[removed_email]" in sanitized["notes"]
