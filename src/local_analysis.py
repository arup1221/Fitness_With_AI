from __future__ import annotations

from typing import Any

from .models import FoodInput, UserProfile
from .utils import clamp_score


def local_food_analysis(profile: UserProfile, food: FoodInput) -> dict[str, Any]:
    text = " ".join([food.food_name, food.cooking_method or "", " ".join(food.ingredients)]).lower()
    digestive_flags = set(profile.digestion_estimates.get("digestive_flags", []))
    metabolic_flags = set(profile.metabolism_estimates.get("metabolic_flags", []))

    gut = 72
    fitness = 70
    metabolism = 70
    recovery = 68
    risks: list[str] = []
    benefits: list[str] = []

    if any(word in text for word in ["fried", "butter", "cream", "cheese", "pizza", "burger"]):
        gut -= 16
        metabolism -= 10
        risks.append("Heavy or high-fat preparation may be less comfortable for your digestion.")
    if any(word in text for word in ["protein", "paneer", "chicken", "egg", "tofu", "dal", "lentil"]):
        fitness += 12
        recovery += 8
        benefits.append("Protein-containing ingredients may support your goal and recovery.")
    if any(word in text for word in ["spicy", "chilli", "chili", "masala"]) and "reflux_tendency" in digestive_flags:
        gut -= 14
        risks.append("Spice may be less suitable when acidity or reflux is active.")
    if any(word in text for word in ["milk", "paneer", "cream", "cheese"]) and "probable_lactose_sensitivity" in digestive_flags:
        gut -= 18
        risks.append("Dairy may worsen bloating or discomfort based on your intolerance profile.")
    if food.extra_context.get("late_night"):
        gut -= 6
        recovery -= 8
        risks.append("Late-night heavy meals may affect digestion and sleep quality.")
    if "likely_higher_protein_need" in metabolic_flags and not benefits:
        fitness -= 8
        risks.append("This may need more protein to fit your current goal better.")

    overall = clamp_score((gut + fitness + metabolism + recovery) / 4)
    verdict = "excellent" if overall >= 85 else "good" if overall >= 72 else "moderate" if overall >= 55 else "caution"

    return {
        "food_name": food.food_name,
        "food_summary": "Local rule-based estimate. Add a Groq API key for richer model-powered personalization.",
        "gut_score": clamp_score(gut),
        "fitness_score": clamp_score(fitness),
        "metabolism_fit_score": clamp_score(metabolism),
        "recovery_score": clamp_score(recovery),
        "overall_personal_food_score": overall,
        "verdict": verdict,
        "why": benefits + risks or ["This food appears moderately suitable based on the available profile."],
        "benefits_for_user": benefits or ["Can fit occasionally with mindful portion and timing."],
        "risks_for_user": risks or ["No major personalized risk flags were found from the current profile."],
        "best_use_case": ["Use when portion is controlled and paired with a balanced meal."],
        "watch_out_for": ["Monitor your digestion and update feedback after eating."],
        "portion_guidance": "Start with a moderate portion and adjust based on fullness and symptoms.",
        "timing_guidance": "Prefer earlier meals if digestion or sleep is sensitive.",
        "safer_alternatives": ["A lighter home-prepared version", "Add protein and fiber-rich sides"],
        "confidence": "medium" if profile.body_profile.age else "low",
    }
