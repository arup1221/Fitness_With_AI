from src.metabolism import ACTIVITY_MULTIPLIERS, estimate_metabolism
from src.models import ActivityProfile, BodyProfile, GoalProfile, SleepRecoveryProfile


def test_male_bmr_tdee() -> None:
    result = estimate_metabolism(
        BodyProfile(age=29, sex="male", height_cm=177, weight_kg=82),
        ActivityProfile(activity_level="moderately_active", workout_days_per_week=4),
        GoalProfile(primary_goal="muscle gain"),
        SleepRecoveryProfile(sleep_hours_avg=7),
    )
    assert result["bmr"] == 1786
    assert result["tdee"] == 2768
    assert result["activity_multiplier"] == ACTIVITY_MULTIPLIERS["moderately_active"]
    assert "likely_higher_protein_need" in result["metabolic_flags"]


def test_female_bmr_tdee() -> None:
    result = estimate_metabolism(
        BodyProfile(age=35, sex="female", height_cm=165, weight_kg=60),
        ActivityProfile(activity_level="lightly_active", workout_days_per_week=2),
        GoalProfile(primary_goal="fat loss"),
    )
    assert result["bmr"] == 1295
    assert result["tdee"] == 1781
    assert "weight_loss_calorie_deficit_context" in result["metabolic_flags"]


def test_missing_data_is_unknown() -> None:
    result = estimate_metabolism(BodyProfile(), ActivityProfile(), GoalProfile())
    assert result["bmr"] is None
    assert result["tdee"] is None
    assert result["metabolic_interpretation"]["estimated_energy_need_band"] == "unknown"
