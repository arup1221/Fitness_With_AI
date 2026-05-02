from __future__ import annotations

from typing import Any

from .models import UserProfile


def build_personalization_summary(profile: UserProfile) -> dict[str, Any]:
    goal = profile.goal_profile.primary_goal or "balanced wellness"
    diet = profile.diet_profile.diet_type or "mixed diet"
    digestive_flags = profile.digestion_estimates.get("digestive_flags", [])
    metabolic_flags = profile.metabolism_estimates.get("metabolic_flags", [])

    caution_patterns = []
    if "bloating_tendency" in digestive_flags:
        caution_patterns.append("large heavy meals, excess dairy, and very oily foods may be less comfortable")
    if "reflux_tendency" in digestive_flags:
        caution_patterns.append("late spicy or acidic meals may be less suitable")
    if "weight_loss_calorie_deficit_context" in metabolic_flags:
        caution_patterns.append("energy-dense foods need portion awareness")

    support_patterns = ["balanced protein, fiber, and minimally processed meals"]
    if "likely_higher_protein_need" in metabolic_flags:
        support_patterns.append("protein-forward meals support training and recovery")
    if "likely_higher_carb_tolerance" in metabolic_flags:
        support_patterns.append("carbohydrates can fit better around workouts")

    return {
        "personalization_summary": {
            "user_type_label": f"{goal} focused {diet} user",
            "goal_priority": [goal],
            "major_food_risk_factors": caution_patterns,
            "major_food_support_factors": support_patterns,
            "best_food_patterns": support_patterns,
            "caution_food_patterns": caution_patterns,
            "meal_timing_guidance": ["Prefer heavier meals earlier when digestion or sleep is sensitive."],
            "recovery_guidance": ["Prioritize enough protein, hydration, and sleep-supportive meal timing."],
        }
    }
