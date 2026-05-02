from src.digestion import estimate_digestion
from src.models import DietProfile, GutProfile, SleepRecoveryProfile


def test_digestive_flags() -> None:
    result = estimate_digestion(
        GutProfile(bloating_frequency="often", acidity_frequency="daily", constipation_frequency="rarely", stool_type=4),
        DietProfile(intolerances=["dairy"]),
        SleepRecoveryProfile(stress_score=8),
    )
    flags = result["digestive_flags"]
    assert "bloating_tendency" in flags
    assert "reflux_tendency" in flags
    assert "probable_lactose_sensitivity" in flags
    assert result["digestion_profile"]["dairy_tolerance"] == "low"
