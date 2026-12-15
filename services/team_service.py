from database.db import db
from database.models import Invitation, Notification, Team, TeamMember
from services.validation import ValidationError


def create_team(captain, data):
    team = Team(
        name=data["name"],
        sport=data["sport"],
        city=data.get("city", ""),
        description=data.get("description", ""),
        captain_id=captain.id,
    )
    db.session.add(team)
    db.session.flush()
    db.session.add(
        TeamMember(team_id=team.id, user_id=captain.id, role="captain")
    )
    db.session.commit()
    return team


def invite_to_team(team, from_user, to_user):
    if to_user.id == from_user.id:
        raise ValidationError("You cannot invite yourself.")
    existing = TeamMember.query.filter_by(
        team_id=team.id, user_id=to_user.id
    ).first()
    if existing:
        raise ValidationError("That player is already on this team.")
    invitation = Invitation(
        kind="team", team_id=team.id,
        from_user_id=from_user.id, to_user_id=to_user.id,
    )
    db.session.add(invitation)
    db.session.add(
        Notification(
            user_id=to_user.id,
            title="Team invitation",
            body=f"{from_user.profile.name} invited you to join {team.name}.",
        )
    )
    db.session.commit()
    return invitation


def accept_invitation(invitation, user):
    if invitation.status != "pending":
        raise ValidationError("This invitation was already answered.")
    invitation.status = "accepted"
    if invitation.kind == "team" and invitation.team_id:
        db.session.add(
            TeamMember(team_id=invitation.team_id, user_id=user.id)
        )
    db.session.commit()
    return invitation
