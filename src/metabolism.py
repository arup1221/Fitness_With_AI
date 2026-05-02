from __future__ import annotations

from typing import Any

from .models import ActivityProfile, BodyProfile, GoalProfile, SleepRecoveryProfile


ACTIVITY_MULTIPLIERS = {
    "sedentary": 1.2,
    "lightly_active": 1.375,
    "moderately_active": 1.55,
    "very_active": 1.725,
    "athlete": 1.9,
}


def estimate_metabolism(
    body: BodyProfile,
    activity: ActivityProfile,
    goal: GoalProfile,
    recovery: SleepRecoveryProfile | None = None,
) -> dict[str, Any]:
    multiplier = ACTIVITY_MULTIPLIERS.get(activity.activity_level or "")
    bmr = None
    tdee = None
    sex = (body.sex or "").strip().lower()

    if body.age and body.height_cm and body.weight_kg and sex in {"male", "female"}:
        offset = 5 if sex == "male" else -161
        bmr = round(10 * body.weight_kg + 6.25 * body.height_cm - 5 * body.age + offset)
        tdee = round(bmr * multiplier) if multiplier else None

    flags: list[str] = []
    if activity.activity_level == "sedentary":
        flags.append("low_activity_risk")
    if (activity.workout_days_per_week or 0) >= 3 or goal.primary_goal in {"muscle gain", "muscle_gain", "performance"}:
        flags.append("likely_higher_protein_need")
    if activity.activity_level in {"moderately_active", "very_active", "athlete"}:
        flags.append("likely_higher_carb_tolerance")
    if goal.primary_goal in {"fat loss", "fat_loss"}:
        flags.append("weight_loss_calorie_deficit_context")
    if goal.primary_goal in {"muscle gain", "muscle_gain"}:
        flags.append("muscle_gain_calorie_surplus_context")
    if recovery and recovery.sleep_hours_avg is not None and recovery.sleep_hours_avg < 6.5:
        flags.append("possible_low_recovery_state")
    if recovery and recovery.stress_score is not None and recovery.stress_score >= 7:
        flags.append("possible_high_stress_state")

    return {
        "bmr": bmr,
        "tdee": tdee,
        "equation_used": "mifflin_st_jeor",
        "activity_multiplier": multiplier,
        "metabolic_interpretation": {
            "estimated_energy_need_band": _energy_band(tdee),
            "probable_carb_tolerance_context": _carb_context(activity.activity_level),
            "probable_protein_priority": "higher" if "likely_higher_protein_need" in flags else "moderate",
            "recovery_energy_need": _recovery_need(activity.workout_days_per_week),
        },
        "metabolic_flags": flags,
    }


def _energy_band(tdee: int | None) -> str:
    if tdee is None:
        return "unknown"
    if tdee < 1800:
        return "low"
    if tdee < 2600:
        return "moderate"
    if tdee < 3400:
        return "high"
    return "very_high"


def _carb_context(activity_level: str | None) -> str:
    if activity_level in {"very_active", "athlete"}:
        return "higher"
    if activity_level in {"lightly_active", "moderately_active"}:
        return "moderate"
    if activity_level == "sedentary":
        return "lower"
    return "unknown"


def _recovery_need(days: int | None) -> str:
    if days is None:
        return "unknown"
    if days >= 5:
        return "high"
    if days >= 2:
        return "moderate"
    return "low"
