from database.models import Profile, Sport
from services.matching_service import compatibility_score, recommended_players


def _profile(sports, skill="Intermediate", city="Mumbai", time="Evening"):
    profile = Profile(name="P", city=city, skill_level=skill,
                      preferred_time=time)
    profile.sports = [Sport(name=name) for name in sports]
    return profile


def test_identical_profiles_score_100():
    score, reasons = compatibility_score(
        _profile(["Football"]), _profile(["Football"]))
    assert score == 100
    assert "Shares Football" in reasons


def test_completely_different_profiles_score_0():
    score, _ = compatibility_score(
        _profile(["Football"], "Advanced", "Mumbai", "Evening"),
        _profile(["Tennis"], "Beginner", "Delhi", "Morning"),
    )
    assert score == 0


def test_partial_sports_share_scores_proportionally():
    # 1 of 2 sports shared: 25 of the 50 sport points, plus 20 + 20 + 10.
    score, _ = compatibility_score(
        _profile(["Football", "Cricket"]),
        _profile(["Football", "Tennis"]),
    )
    assert score == 75


def test_same_city_and_time_only():
    score, reasons = compatibility_score(
        _profile(["Football"], "Advanced", "Mumbai", "Evening"),
        _profile(["Tennis"], "Advanced", "Mumbai", "Evening"),
    )
    assert score == 50
    assert "Same skill level" in reasons
    assert "Same city" in reasons


def test_recommended_players_rank_best_first(app):
    me = _profile(["Football"])
    me.id = 1
    others = [
        _profile(["Tennis"], "Beginner", "Delhi", "Morning"),
        _profile(["Football"]),
    ]
    for i, profile in enumerate(others, start=2):
        profile.id = i
    ranked = recommended_players(me, others)
    assert ranked[0][0] == 100
    assert ranked[-1][0] == 0
