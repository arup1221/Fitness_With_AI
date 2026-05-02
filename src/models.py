from __future__ import annotations

from typing import Any, Literal
from uuid import uuid4

from pydantic import BaseModel, Field


Frequency = Literal["never", "rarely", "sometimes", "often", "daily"]
ActivityLevel = Literal["sedentary", "lightly_active", "moderately_active", "very_active", "athlete"]


class BodyProfile(BaseModel):
    age: int | None = None
    sex: str | None = None
    height_cm: float | None = None
    weight_kg: float | None = None
    body_fat_percent: float | None = None


class GoalProfile(BaseModel):
    primary_goal: str | None = None
    secondary_goals: list[str] = Field(default_factory=list)


class ActivityProfile(BaseModel):
    activity_level: ActivityLevel | None = None
    workout_days_per_week: int | None = None
    workout_type: list[str] = Field(default_factory=list)
    daily_steps_avg: int | None = None


class DietProfile(BaseModel):
    diet_type: str | None = None
    allergies: list[str] = Field(default_factory=list)
    intolerances: list[str] = Field(default_factory=list)
    cuisine_preferences: list[str] = Field(default_factory=list)
    discomfort_foods: list[str] = Field(default_factory=list)


class GutProfile(BaseModel):
    bloating_frequency: Frequency | None = None
    gas_frequency: Frequency | None = None
    acidity_frequency: Frequency | None = None
    constipation_frequency: Frequency | None = None
    loose_motion_frequency: Frequency | None = None
    stomach_pain_frequency: Frequency | None = None
    stool_type: int | None = None


class SleepRecoveryProfile(BaseModel):
    sleep_hours_avg: float | None = None
    sleep_quality: str | None = None
    resting_heart_rate: int | None = None
    hrv: float | None = None
    stress_score: float | None = None
    spo2: float | None = None
    blood_pressure_systolic: int | None = None
    blood_pressure_diastolic: int | None = None


class Biomarkers(BaseModel):
    hba1c: float | None = None
    fasting_glucose: float | None = None
    vitamin_d: float | None = None
    triglycerides: float | None = None
    ldl: float | None = None
    hdl: float | None = None
    crp: float | None = None


class Consent(BaseModel):
    health_data_allowed: bool = True
    wearable_data_allowed: bool = False
    recipe_mode_allowed: bool = True


class UserProfile(BaseModel):
    user_id: str = Field(default_factory=lambda: str(uuid4()))
    profile_version: int = 1
    body_profile: BodyProfile = Field(default_factory=BodyProfile)
    goal_profile: GoalProfile = Field(default_factory=GoalProfile)
    activity_profile: ActivityProfile = Field(default_factory=ActivityProfile)
    diet_profile: DietProfile = Field(default_factory=DietProfile)
    gut_profile: GutProfile = Field(default_factory=GutProfile)
    sleep_recovery_profile: SleepRecoveryProfile = Field(default_factory=SleepRecoveryProfile)
    biomarkers: Biomarkers = Field(default_factory=Biomarkers)
    metabolism_estimates: dict[str, Any] = Field(default_factory=dict)
    digestion_estimates: dict[str, Any] = Field(default_factory=dict)
    personalization_summary: dict[str, Any] = Field(default_factory=dict)
    food_response_memory: list[dict[str, Any]] = Field(default_factory=list)
    consent: Consent = Field(default_factory=Consent)


class FoodInput(BaseModel):
    food_name: str
    portion_size: str | None = None
    ingredients: list[str] = Field(default_factory=list)
    meal_time: str | None = None
    cooking_method: str | None = None
    extra_context: dict[str, Any] = Field(default_factory=dict)
