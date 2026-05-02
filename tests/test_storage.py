from pathlib import Path

from src.models import BodyProfile, UserProfile
from src.storage import Repository


def test_repository_save_load_reset() -> None:
    db_path = Path("data/test_storage.sqlite3")
    if db_path.exists():
        db_path.unlink()
    repo = Repository(db_path)
    profile = UserProfile(body_profile=BodyProfile(age=33))
    repo.save_profile(profile)
    loaded = repo.load_profile()
    assert loaded is not None
    assert loaded.body_profile.age == 33

    repo.save_analysis("banana", {"food_name": "banana"}, {"verdict": "good"})
    assert repo.list_analyses()[0]["food_name"] == "banana"

    result = repo.reset_user()
    assert result["reset_complete"] is True
    assert repo.load_profile() is None
    assert repo.list_analyses() == []
