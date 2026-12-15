from database.db import db
from database.models import Match, MatchParticipant, Notification
from services.validation import ValidationError


def create_match(organiser, data):
    match = Match(
        title=data["title"],
        sport=data["sport"],
        city=data.get("city", ""),
        venue_id=data.get("venue_id"),
        venue_name=data.get("venue_name", ""),
        date=data["date"],
        time=data["time"],
        max_players=data["max_players"],
        skill_required=data.get("skill_required", "Any"),
        description=data.get("description", ""),
        organiser_id=organiser.id,
    )
    db.session.add(match)
    db.session.add(
        MatchParticipant(match=match, user_id=organiser.id, status="approved")
    )
    db.session.commit()
    return match


def approved_count(match):
    return MatchParticipant.query.filter_by(
        match_id=match.id, status="approved"
    ).count()


def join_match(user, match):
    if match.status != "open":
        raise ValidationError("This match is not open for joining.")
    if approved_count(match) >= match.max_players:
        raise ValidationError("This match is already full.")
    existing = MatchParticipant.query.filter_by(
        match_id=match.id, user_id=user.id
    ).first()
    if existing:
        raise ValidationError(f"You already have a {existing.status} request.")
    participant = MatchParticipant(
        match_id=match.id, user_id=user.id, status="pending"
    )
    db.session.add(participant)
    db.session.add(
        Notification(
            user_id=match.organiser_id,
            title="New join request",
            body=f"{user.profile.name} asked to join {match.title}.",
        )
    )
    db.session.commit()
    return participant


def decide_participant(match, participant, approve):
    participant.status = "approved" if approve else "rejected"
    db.session.add(
        Notification(
            user_id=participant.user_id,
            title=f"Join request {'approved' if approve else 'declined'}",
            body=f"Your request to join {match.title} was "
            f"{'approved' if approve else 'declined'}.",
        )
    )
    db.session.commit()
    return participant


def cancel_match(match):
    match.status = "cancelled"
    db.session.commit()
    return match
