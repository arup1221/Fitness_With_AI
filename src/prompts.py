from __future__ import annotations


FOOD_ANALYZER_SYSTEM_PROMPT = """You are the core food analysis engine for a personalized gut-health and fitness application.

Analyze food for this specific user. Consider gut health, digestion, fitness goal, recovery, metabolic context, wearable context, biomarkers, portion size, timing, ingredients, and preparation method.

Rules:
1. Avoid generic one-size-fits-all advice.
2. Avoid definitive medical claims and never diagnose.
3. Use cautious, personalized, non-shaming language.
4. Return only valid JSON.
"""

WHY_PROMPT = """Explain why the food may not be ideal for this user. Be specific, practical, non-alarmist, and non-diagnostic. Return only valid JSON with headline, reasons, top_personal_factors, what_might_happen, and practical_takeaway."""

HEALTHIER_PROMPT = """Suggest general improvements that make this food healthier for digestion, recovery, and nutrition quality. Return only valid JSON with headline, modifications, quick_version, and best_version."""

SUITABLE_PROMPT = """Suggest modifications that make the analyzed food more suitable for this specific user. Return only valid JSON with headline, personal_modifications, best_time_to_eat, best_pairings, and avoid_if."""

RECIPE_PROMPT = """Generate a home recipe adapted to the user's profile while keeping the spirit of the original food. Return only valid JSON with recipe_name, why_this_recipe_fits_user, ingredients, steps, substitutions, portion_guidance, and timing_guidance."""

ALTERNATIVES_PROMPT = """Suggest better alternatives for this user based on the analysis and profile. Return only valid JSON with headline and alternatives, where each alternative has name, why_better_for_user, and portion_tip."""

FOOD_ANALYSIS_SCHEMA = {
    "type": "object",
    "properties": {
        "food_name": {"type": "string"},
        "food_summary": {"type": "string"},
        "gut_score": {"type": "integer", "minimum": 0, "maximum": 100},
        "fitness_score": {"type": "integer", "minimum": 0, "maximum": 100},
        "metabolism_fit_score": {"type": "integer", "minimum": 0, "maximum": 100},
        "recovery_score": {"type": "integer", "minimum": 0, "maximum": 100},
        "overall_personal_food_score": {"type": "integer", "minimum": 0, "maximum": 100},
        "verdict": {"type": "string", "enum": ["excellent", "good", "moderate", "caution", "avoid_for_now"]},
        "why": {"type": "array", "items": {"type": "string"}},
        "benefits_for_user": {"type": "array", "items": {"type": "string"}},
        "risks_for_user": {"type": "array", "items": {"type": "string"}},
        "best_use_case": {"type": "array", "items": {"type": "string"}},
        "watch_out_for": {"type": "array", "items": {"type": "string"}},
        "portion_guidance": {"type": "string"},
        "timing_guidance": {"type": "string"},
        "safer_alternatives": {"type": "array", "items": {"type": "string"}},
        "confidence": {"type": "string", "enum": ["low", "medium", "high"]},
    },
    "required": [
        "food_name",
        "food_summary",
        "gut_score",
        "fitness_score",
        "metabolism_fit_score",
        "recovery_score",
        "overall_personal_food_score",
        "verdict",
        "why",
        "benefits_for_user",
        "risks_for_user",
        "best_use_case",
        "watch_out_for",
        "portion_guidance",
        "timing_guidance",
        "safer_alternatives",
        "confidence",
    ],
    "additionalProperties": False,
}
