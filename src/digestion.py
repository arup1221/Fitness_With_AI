from __future__ import annotations

from typing import Any

from .models import DietProfile, GutProfile, SleepRecoveryProfile


HIGH_FREQ = {"often", "daily"}
MEDIUM_FREQ = {"sometimes"}


def estimate_digestion(gut: GutProfile, diet: DietProfile, recovery: SleepRecoveryProfile | None = None) -> dict[str, Any]:
    flags: list[str] = []
    intolerances = {item.lower() for item in diet.intolerances + diet.discomfort_foods}

    bloating = _level_from_frequency(gut.bloating_frequency)
    reflux = _level_from_frequency(gut.acidity_frequency)
    constipation = _constipation_level(gut)

    if bloating == "high" or gut.gas_frequency in HIGH_FREQ:
        flags.append("bloating_tendency")
    if reflux == "high":
        flags.append("reflux_tendency")
    if constipation == "high":
        flags.append("constipation_tendency")
    if any("dairy" in item or "lactose" in item or "milk" in item for item in intolerances):
        flags.append("probable_lactose_sensitivity")
    if any("gluten" in item or "wheat" in item for item in intolerances):
        flags.append("possible_gluten_sensitivity")
    if recovery and recovery.sleep_quality in {"poor", "mixed"}:
        flags.append("possible_low_recovery_state")
    if recovery and recovery.stress_score is not None and recovery.stress_score >= 7:
        flags.append("possible_stress_sensitive_digestion")

    spicy_tolerance = "low" if reflux == "high" or any("spicy" in item for item in intolerances) else "medium"
    dairy_tolerance = "low" if "probable_lactose_sensitivity" in flags else "medium"
    stability = "low" if len(flags) >= 3 else "medium" if flags else "high"

    return {
        "digestion_profile": {
            "overall_digestive_stability": stability,
            "bloating_tendency": bloating,
            "reflux_tendency": reflux,
            "constipation_tendency": constipation,
            "heavy_meal_tolerance": "low" if reflux == "high" or bloating == "high" else "medium",
            "spicy_food_tolerance": spicy_tolerance,
            "dairy_tolerance": dairy_tolerance,
            "ultra_processed_food_tolerance": "low" if flags else "medium",
        },
        "digestive_flags": flags,
    }


def _level_from_frequency(value: str | None) -> str:
    if value in HIGH_FREQ:
        return "high"
    if value in MEDIUM_FREQ:
        return "medium"
    if value in {"never", "rarely"}:
        return "low"
    return "unknown"


def _constipation_level(gut: GutProfile) -> str:
    if gut.constipation_frequency in HIGH_FREQ or (gut.stool_type is not None and gut.stool_type <= 2):
        return "high"
    if gut.constipation_frequency in MEDIUM_FREQ:
        return "medium"
    if gut.constipation_frequency in {"never", "rarely"}:
        return "low"
    return "unknown"
