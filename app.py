from __future__ import annotations

from typing import Any

import streamlit as st

from src.config import load_settings
from src.digestion import estimate_digestion
from src.groq_client import GroqConfigurationError, GroqJSONClient
from src.local_analysis import local_food_analysis
from src.metabolism import estimate_metabolism
from src.models import (
    ActivityProfile,
    Biomarkers,
    BodyProfile,
    DietProfile,
    FoodInput,
    GoalProfile,
    GutProfile,
    SleepRecoveryProfile,
    UserProfile,
)
from src.prompts import ALTERNATIVES_PROMPT, HEALTHIER_PROMPT, RECIPE_PROMPT, SUITABLE_PROMPT, WHY_PROMPT
from src.storage import Repository
from src.summary import build_personalization_summary
from src.utils import split_csv


st.set_page_config(page_title="Gut & Fitness Food Intelligence", page_icon="food", layout="wide")


st.markdown(
    """
    <style>
    .result-card {
        border: 1px solid rgba(120, 120, 120, 0.24);
        border-radius: 8px;
        padding: 0.9rem 1rem;
        margin: 0.45rem 0;
        background: rgba(250, 250, 250, 0.04);
    }
    .section-title {
        font-size: 0.92rem;
        font-weight: 700;
        margin: 0 0 0.35rem 0;
    }
    .muted-text {
        color: rgba(120, 120, 120, 0.95);
        font-size: 0.88rem;
    }
    .chip {
        display: inline-block;
        border: 1px solid rgba(120, 120, 120, 0.28);
        border-radius: 999px;
        padding: 0.18rem 0.55rem;
        margin: 0.14rem 0.2rem 0.14rem 0;
        font-size: 0.84rem;
        background: rgba(120, 120, 120, 0.08);
    }
    .verdict {
        display: inline-block;
        border-radius: 999px;
        padding: 0.28rem 0.7rem;
        font-size: 0.86rem;
        font-weight: 700;
        text-transform: capitalize;
        background: rgba(43, 125, 91, 0.14);
        border: 1px solid rgba(43, 125, 91, 0.28);
    }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_resource
def repo() -> Repository:
    return Repository(load_settings().db_path)


def main() -> None:
    settings = load_settings()
    storage = repo()
    profile = storage.load_profile()

    st.title("Personalized Gut & Fitness Food Intelligence")
    st.caption("Privacy-first food suitability guidance using local profile logic and Groq-powered analysis.")

    with st.sidebar:
        st.subheader("Status")
        st.write("Groq:", "configured" if settings.groq_api_key else "missing API key")
        if st.button("Reset profile", use_container_width=True):
            result = storage.reset_user()
            st.success(f"Reset complete: {', '.join(result['cleared_items'])}")
            st.rerun()

    if profile is None:
        st.info("Complete onboarding to build a local, pseudonymized personalization profile.")
        render_onboarding(storage)
        return

    profile = render_profile_dashboard(storage, profile)
    render_food_analysis(storage, profile, settings)


def render_onboarding(storage: Repository) -> None:
    with st.form("onboarding"):
        st.subheader("Part A: Core Body and Goal")
        col1, col2, col3, col4 = st.columns(4)
        age = col1.number_input("Age", min_value=13, max_value=100, value=29)
        sex = col2.selectbox("Sex", ["male", "female", "other/prefer_not_to_say"])
        height_cm = col3.number_input("Height in cm", min_value=100.0, max_value=230.0, value=170.0)
        weight_kg = col4.number_input("Weight in kg", min_value=30.0, max_value=250.0, value=70.0)
        primary_goal = st.selectbox("Primary goal", ["fat loss", "muscle gain", "gut health", "performance", "maintenance", "longevity"])

        st.subheader("Part B: Activity")
        col1, col2, col3 = st.columns(3)
        activity_level = col1.selectbox("Activity level", ["sedentary", "lightly_active", "moderately_active", "very_active", "athlete"])
        workout_days = col2.number_input("Workout days per week", min_value=0, max_value=7, value=3)
        daily_steps = col3.number_input("Average steps per day, optional", min_value=0, max_value=50000, value=0)
        workout_type = st.multiselect("Workout type", ["strength", "cardio", "yoga", "sports", "walking", "mobility"])

        st.subheader("Part C: Diet and Restrictions")
        diet_type = st.selectbox("Diet type", ["mixed", "vegetarian", "vegan", "eggetarian", "pescatarian", "keto", "other"])
        allergies = st.text_input("Allergies, comma separated")
        intolerances = st.text_input("Intolerances, comma separated")
        discomfort_foods = st.text_input("Foods that usually cause discomfort, comma separated")

        st.subheader("Part D: Digestion")
        frequencies = ["never", "rarely", "sometimes", "often", "daily"]
        col1, col2, col3 = st.columns(3)
        bloating = col1.selectbox("Bloating frequency", frequencies, index=2)
        gas = col2.selectbox("Gas frequency", frequencies, index=2)
        acidity = col3.selectbox("Acidity frequency", frequencies, index=1)
        col1, col2, col3 = st.columns(3)
        constipation = col1.selectbox("Constipation frequency", frequencies, index=1)
        loose_motion = col2.selectbox("Loose motion frequency", frequencies, index=1)
        pain = col3.selectbox("Stomach pain frequency", frequencies, index=1)
        stool_type = st.slider("Stool type (Bristol 1-7)", 1, 7, 4)

        st.subheader("Part E: Sleep and Recovery")
        col1, col2, col3 = st.columns(3)
        sleep_hours = col1.number_input("Average sleep hours", min_value=0.0, max_value=14.0, value=7.0, step=0.5)
        sleep_quality = col2.selectbox("Sleep quality", ["poor", "mixed", "fair", "strong"])
        resting_hr = col3.number_input("Resting heart rate, optional", min_value=0, max_value=220, value=0)
        col1, col2, col3 = st.columns(3)
        hrv = col1.number_input("HRV, optional", min_value=0.0, max_value=250.0, value=0.0)
        stress = col2.number_input("Stress score 0-10, optional", min_value=0.0, max_value=10.0, value=0.0)
        spo2 = col3.number_input("SpO2, optional", min_value=0.0, max_value=100.0, value=0.0)
        col1, col2 = st.columns(2)
        bp_sys = col1.number_input("Blood pressure systolic, optional", min_value=0, max_value=250, value=0)
        bp_dia = col2.number_input("Blood pressure diastolic, optional", min_value=0, max_value=150, value=0)

        st.subheader("Part F: Biomarkers, Optional")
        col1, col2, col3, col4 = st.columns(4)
        hba1c = col1.number_input("HbA1c", value=0.0)
        fasting_glucose = col2.number_input("Fasting glucose", value=0.0)
        vitamin_d = col3.number_input("Vitamin D", value=0.0)
        ldl = col4.number_input("LDL", value=0.0)
        col1, col2, col3 = st.columns(3)
        hdl = col1.number_input("HDL", value=0.0)
        triglycerides = col2.number_input("Triglycerides", value=0.0)
        crp = col3.number_input("CRP", value=0.0)

        submitted = st.form_submit_button("Create profile", type="primary")

    if submitted:
        body = BodyProfile(age=age, sex=sex if sex in {"male", "female"} else None, height_cm=height_cm, weight_kg=weight_kg)
        activity = ActivityProfile(
            activity_level=activity_level,
            workout_days_per_week=workout_days,
            workout_type=workout_type,
            daily_steps_avg=daily_steps or None,
        )
        diet = DietProfile(
            diet_type=diet_type,
            allergies=split_csv(allergies),
            intolerances=split_csv(intolerances),
            discomfort_foods=split_csv(discomfort_foods),
        )
        gut = GutProfile(
            bloating_frequency=bloating,
            gas_frequency=gas,
            acidity_frequency=acidity,
            constipation_frequency=constipation,
            loose_motion_frequency=loose_motion,
            stomach_pain_frequency=pain,
            stool_type=stool_type,
        )
        recovery = SleepRecoveryProfile(
            sleep_hours_avg=sleep_hours,
            sleep_quality=sleep_quality,
            resting_heart_rate=resting_hr or None,
            hrv=hrv or None,
            stress_score=stress or None,
            spo2=spo2 or None,
            blood_pressure_systolic=bp_sys or None,
            blood_pressure_diastolic=bp_dia or None,
        )
        biomarkers = Biomarkers(
            hba1c=hba1c or None,
            fasting_glucose=fasting_glucose or None,
            vitamin_d=vitamin_d or None,
            ldl=ldl or None,
            hdl=hdl or None,
            triglycerides=triglycerides or None,
            crp=crp or None,
        )
        profile = UserProfile(
            body_profile=body,
            goal_profile=GoalProfile(primary_goal=primary_goal),
            activity_profile=activity,
            diet_profile=diet,
            gut_profile=gut,
            sleep_recovery_profile=recovery,
            biomarkers=biomarkers,
        )
        profile.metabolism_estimates = estimate_metabolism(body, activity, profile.goal_profile, recovery)
        profile.digestion_estimates = estimate_digestion(gut, diet, recovery)
        profile.personalization_summary = build_personalization_summary(profile)
        storage.save_profile(profile)
        st.success("Profile created.")
        st.rerun()


def render_profile_dashboard(storage: Repository, profile: UserProfile) -> UserProfile:
    with st.expander("Your local personalization profile", expanded=True):
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("BMR", profile.metabolism_estimates.get("bmr") or "unknown")
        col2.metric("TDEE", profile.metabolism_estimates.get("tdee") or "unknown")
        col3.metric("Digestion", profile.digestion_estimates.get("digestion_profile", {}).get("overall_digestive_stability", "unknown"))
        col4.metric("Goal", profile.goal_profile.primary_goal or "unknown")
        render_personalization_summary(profile.personalization_summary)
        # Raw JSON debug view. Uncomment when you want to inspect the exact model/profile payload.
        # st.json(profile.personalization_summary)
    return profile


def render_food_analysis(storage: Repository, profile: UserProfile, settings: Any) -> None:
    st.subheader("Analyze a food")
    with st.form("food_form"):
        food_name = st.text_input("Food name", value="Paneer Butter Masala")
        portion_size = st.text_input("Portion size", value="1 medium bowl")
        ingredients = st.text_area("Ingredients, comma separated", value="paneer, butter, cream, tomato, spices")
        col1, col2 = st.columns(2)
        meal_time = col1.selectbox("Meal time", ["breakfast", "lunch", "snack", "dinner", "late_night"])
        cooking_method = col2.text_input("Cooking method", value="restaurant_style_curry")
        col1, col2, col3 = st.columns(3)
        before_workout = col1.checkbox("Before workout")
        after_workout = col2.checkbox("After workout")
        late_night = col3.checkbox("Late night", value=meal_time == "late_night")
        submitted = st.form_submit_button("Analyze food", type="primary")

    if submitted:
        food = FoodInput(
            food_name=food_name,
            portion_size=portion_size,
            ingredients=split_csv(ingredients),
            meal_time=meal_time,
            cooking_method=cooking_method,
            extra_context={"before_workout": before_workout, "after_workout": after_workout, "late_night": late_night},
        )
        context = build_context(profile)
        try:
            analysis = GroqJSONClient(settings).analyze_food(context, food.model_dump())
            st.session_state["analysis_source"] = "Groq"
        except (GroqConfigurationError, Exception) as exc:
            analysis = local_food_analysis(profile, food)
            st.session_state["analysis_source"] = f"local fallback ({exc})"
        st.session_state["last_food"] = food.model_dump()
        st.session_state["last_analysis"] = analysis
        storage.save_analysis(food.food_name, food.model_dump(), analysis)

    analysis = st.session_state.get("last_analysis")
    if not analysis:
        return

    st.caption(f"Analysis source: {st.session_state.get('analysis_source', 'unknown')}")
    render_analysis_result(analysis)
    render_action_buttons(storage, profile, settings, st.session_state.get("last_food", {}), analysis)


def render_analysis_result(analysis: dict[str, Any]) -> None:
    col1, col2, col3, col4, col5 = st.columns(5)
    col1.metric("Overall", analysis.get("overall_personal_food_score"))
    col2.metric("Gut", analysis.get("gut_score"))
    col3.metric("Fitness", analysis.get("fitness_score"))
    col4.metric("Metabolism", analysis.get("metabolism_fit_score"))
    col5.metric("Recovery", analysis.get("recovery_score"))
    st.markdown(f"<span class='verdict'>{_display_value(analysis.get('verdict'))}</span>", unsafe_allow_html=True)
    st.markdown(f"<div class='result-card'>{_display_value(analysis.get('food_summary'))}</div>", unsafe_allow_html=True)

    col1, col2 = st.columns(2)
    with col1:
        render_text_list("Why", analysis.get("why", []))
        render_text_list("Benefits for you", analysis.get("benefits_for_user", []))
        render_text_list("Best use case", analysis.get("best_use_case", []))
    with col2:
        render_text_list("Risks for you", analysis.get("risks_for_user", []))
        render_text_list("Watch out for", analysis.get("watch_out_for", []))
        render_text_list("Safer alternatives", analysis.get("safer_alternatives", []))

    col1, col2 = st.columns(2)
    render_note(col1, "Portion guidance", analysis.get("portion_guidance"))
    render_note(col2, "Timing guidance", analysis.get("timing_guidance"))
    st.caption(f"Confidence: {_display_value(analysis.get('confidence'))}")


def render_action_buttons(storage: Repository, profile: UserProfile, settings: Any, food: dict[str, Any], analysis: dict[str, Any]) -> None:
    st.subheader("Next steps")
    cols = st.columns(5)
    actions = [
        ("Why this is not good for me", WHY_PROMPT, "why"),
        ("How to make it healthier", HEALTHIER_PROMPT, "healthier"),
        ("Make it suitable for me", SUITABLE_PROMPT, "suitable"),
        ("Show better alternatives", ALTERNATIVES_PROMPT, "alternatives"),
        ("Home recipe", RECIPE_PROMPT, "recipe"),
    ]

    for idx, (label, prompt, key) in enumerate(actions):
        if cols[idx].button(label, use_container_width=True):
            payload = {"profile": build_context(profile), "food_input": food, "analysis": analysis}
            try:
                st.session_state[f"action_{key}"] = GroqJSONClient(settings).action_json(prompt, payload, key)
            except (GroqConfigurationError, Exception) as exc:
                st.session_state[f"action_{key}"] = {"notice": f"Groq action unavailable: {exc}", "local_tip": analysis.get("portion_guidance")}

    for _, _, key in actions:
        if st.session_state.get(f"action_{key}"):
            with st.expander(key.replace("_", " ").title(), expanded=True):
                render_beautiful_payload(st.session_state[f"action_{key}"])
                # Raw JSON debug view. Uncomment when you want to inspect the exact response.
                # st.json(st.session_state[f"action_{key}"])

    with st.form("feedback"):
        feedback_text = st.text_area("Save my response after eating")
        symptoms = st.multiselect("Symptoms noticed", ["none", "bloating", "gas", "acidity", "constipation", "loose motion", "stomach pain", "low energy"])
        if st.form_submit_button("Save feedback"):
            storage.save_feedback(analysis.get("food_name", "unknown"), {"feedback": feedback_text, "symptoms": symptoms})
            st.success("Feedback saved locally.")


def build_context(profile: UserProfile) -> dict[str, Any]:
    return {
        "body_profile": profile.body_profile.model_dump(),
        "goal_profile": profile.goal_profile.model_dump(),
        "activity_profile": profile.activity_profile.model_dump(),
        "diet_profile": profile.diet_profile.model_dump(),
        "gut_profile": profile.gut_profile.model_dump(),
        "sleep_recovery_profile": profile.sleep_recovery_profile.model_dump(),
        "biomarkers": profile.biomarkers.model_dump(),
        "metabolism": profile.metabolism_estimates,
        "digestion": profile.digestion_estimates,
        "personalization_summary": profile.personalization_summary,
    }


def render_personalization_summary(summary_payload: dict[str, Any]) -> None:
    summary = summary_payload.get("personalization_summary", summary_payload)
    st.markdown(f"**{_display_value(summary.get('user_type_label', 'Personalized profile'))}**")

    col1, col2 = st.columns(2)
    with col1:
        render_text_list("Goal priority", summary.get("goal_priority", []), chips=True)
        render_text_list("Best food patterns", summary.get("best_food_patterns", []))
        render_text_list("Major support factors", summary.get("major_food_support_factors", []))
    with col2:
        render_text_list("Caution food patterns", summary.get("caution_food_patterns", []))
        render_text_list("Major risk factors", summary.get("major_food_risk_factors", []))
        render_text_list("Meal timing guidance", summary.get("meal_timing_guidance", []))
    render_text_list("Recovery guidance", summary.get("recovery_guidance", []))


def render_beautiful_payload(payload: dict[str, Any]) -> None:
    if not isinstance(payload, dict):
        st.write(payload)
        return

    headline = payload.get("headline") or payload.get("recipe_name") or payload.get("notice")
    if headline:
        st.markdown(f"**{_display_value(headline)}**")

    for key, value in payload.items():
        if key in {"headline", "recipe_name", "notice"}:
            continue
        render_payload_value(_labelize(key), value)


def render_payload_value(label: str, value: Any) -> None:
    if value in (None, "", [], {}):
        return
    if isinstance(value, list):
        if all(isinstance(item, dict) for item in value):
            st.markdown(f"<div class='section-title'>{label}</div>", unsafe_allow_html=True)
            for item in value:
                render_dict_card(item)
            return
        render_text_list(label, value)
        return
    if isinstance(value, dict):
        st.markdown(f"<div class='section-title'>{label}</div>", unsafe_allow_html=True)
        render_dict_card(value)
        return
    render_note(st, label, value)


def render_dict_card(payload: dict[str, Any]) -> None:
    st.markdown("<div class='result-card'>", unsafe_allow_html=True)
    for key, value in payload.items():
        if isinstance(value, list):
            render_text_list(_labelize(key), value)
        elif isinstance(value, dict):
            st.markdown(f"**{_labelize(key)}**")
            st.table([{"Field": _labelize(child_key), "Value": _display_value(child_value)} for child_key, child_value in value.items()])
        else:
            st.markdown(f"**{_labelize(key)}:** {_display_value(value)}")
    st.markdown("</div>", unsafe_allow_html=True)


def render_text_list(label: str, values: Any, chips: bool = False) -> None:
    items = values if isinstance(values, list) else [values]
    items = [item for item in items if item not in (None, "")]
    if not items:
        return

    st.markdown(f"<div class='section-title'>{label}</div>", unsafe_allow_html=True)
    if chips:
        chips_html = "".join(f"<span class='chip'>{_display_value(item)}</span>" for item in items)
        st.markdown(chips_html, unsafe_allow_html=True)
        return
    for item in items:
        st.markdown(f"- {_display_value(item)}")


def render_note(container: Any, label: str, value: Any) -> None:
    if value in (None, ""):
        return
    container.markdown(
        f"<div class='result-card'><div class='section-title'>{label}</div>"
        f"<div>{_display_value(value)}</div></div>",
        unsafe_allow_html=True,
    )


def _labelize(value: str) -> str:
    return value.replace("_", " ").strip().title()


def _display_value(value: Any) -> str:
    if value is None:
        return "Unknown"
    if isinstance(value, bool):
        return "Yes" if value else "No"
    if isinstance(value, (list, tuple)):
        return ", ".join(_display_value(item) for item in value)
    if isinstance(value, dict):
        return ", ".join(f"{_labelize(str(key))}: {_display_value(child)}" for key, child in value.items())
    return str(value).replace("_", " ")


if __name__ == "__main__":
    main()
