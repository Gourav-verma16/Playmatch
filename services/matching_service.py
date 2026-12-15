"""Compatibility scoring between two player profiles.

Points: shared sports 50, same skill level 20, same city 20, same
preferred playing time 10. The sports share is proportional: sharing
1 of 2 sports scores 25 of the 50 points.
"""


def _sports(profile):
    if profile is None:
        return set()
    return {sport.name for sport in (profile.sports or [])}


def compatibility_score(a, b):
    """Return (score 0-100, [reasons]) for profiles a and b."""
    reasons = []
    score = 0
    sports_a, sports_b = _sports(a), _sports(b)
    if sports_a and sports_b:
        shared = sports_a & sports_b
        points = round(50 * len(shared) / max(len(sports_a), len(sports_b)))
        score += points
        if shared:
            reasons.append(f"Shares {', '.join(sorted(shared))}")
    if a and b and a.skill_level and a.skill_level == b.skill_level:
        score += 20
        reasons.append("Same skill level")
    if a and b and a.city and a.city.lower() == b.city.lower():
        score += 20
        reasons.append("Same city")
    if (
        a
        and b
        and a.preferred_time
        and a.preferred_time == b.preferred_time
    ):
        score += 10
        reasons.append("Same preferred time")
    return min(score, 100), reasons


def recommended_players(me, candidates):
    """Candidates (Profile objects) ranked best match first."""
    mine = me.profile if hasattr(me, "profile") else me
    ranked = []
    for candidate in candidates:
        profile = candidate.profile if hasattr(candidate, "profile") else candidate
        if profile is None or (mine and profile.id == mine.id):
            continue
        score, reasons = compatibility_score(mine, profile)
        ranked.append((score, reasons, candidate))
    ranked.sort(key=lambda item: (-item[0], item[2].id))
    return ranked
