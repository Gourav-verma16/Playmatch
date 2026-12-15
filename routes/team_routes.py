from flask import (
    Blueprint, flash, redirect, render_template, request, url_for,
)

from database.db import db
from database.models import Invitation, Team, TeamMember, User
from routes.helpers import current_user, json_body, login_required, success
from services.team_service import (
    accept_invitation, create_team, invite_to_team,
)
from services.validation import ValidationError, require_choice, require_str

team_bp = Blueprint("teams", __name__)
SPORTS = ["Football", "Cricket", "Badminton", "Basketball", "Tennis"]


def _team_dict(team):
    return {
        "id": team.id, "name": team.name, "sport": team.sport,
        "city": team.city, "description": team.description,
        "captain_id": team.captain_id,
        "members": len(team.members),
        "captain": team.captain.profile.name
        if team.captain and team.captain.profile else "",
    }


@team_bp.get("/teams")
@login_required
def teams_list():
    return render_template("teams.html", teams=Team.query.all())


@team_bp.post("/teams/new")
@login_required
def create_team_post():
    data = {
        "name": require_str(request.form.get("name", ""), "Team name", 1, 100),
        "sport": require_choice(request.form.get("sport", ""), "Sport", SPORTS),
        "city": require_str(request.form.get("city", ""), "City", 1, 80),
        "description": request.form.get("description", "")[:500],
    }
    team = create_team(current_user(), data)
    flash("Team created.")
    return redirect(url_for("teams.team_detail", team_id=team.id))


@team_bp.get("/teams/<int:team_id>")
@login_required
def team_detail(team_id):
    team = Team.query.get_or_404(team_id)
    me = current_user()
    member = TeamMember.query.filter_by(
        team_id=team.id, user_id=me.id
    ).first()
    others = User.query.filter(
        User.id != me.id, User.is_blocked.is_(False)
    ).all()
    return render_template(
        "teams.html", teams=Team.query.all(), team=team,
        member=member, others=others,
    )


@team_bp.post("/teams/<int:team_id>/invite")
@login_required
def invite_post(team_id):
    team = Team.query.get_or_404(team_id)
    me = current_user()
    if team.captain_id != me.id:
        raise ValidationError("Only the captain can invite players.")
    target = User.query.get_or_404(int(request.form.get("user_id", 0)))
    invite_to_team(team, me, target)
    flash(f"Invitation sent to {target.profile.name}.")
    return redirect(url_for("teams.team_detail", team_id=team.id))


@team_bp.post("/teams/<int:team_id>/join")
@login_required
def join_team_post(team_id):
    team = Team.query.get_or_404(team_id)
    me = current_user()
    if TeamMember.query.filter_by(team_id=team.id, user_id=me.id).first():
        raise ValidationError("You are already on this team.")
    db.session.add(TeamMember(team_id=team.id, user_id=me.id))
    db.session.commit()
    flash(f"Welcome to {team.name}.")
    return redirect(url_for("teams.team_detail", team_id=team.id))


@team_bp.post("/teams/<int:team_id>/members/<int:member_id>/remove")
@login_required
def remove_member(team_id, member_id):
    team = Team.query.get_or_404(team_id)
    me = current_user()
    if team.captain_id != me.id:
        raise ValidationError("Only the captain can remove members.")
    member = TeamMember.query.get_or_404(member_id)
    if member.user_id == team.captain_id:
        raise ValidationError("The captain cannot be removed.")
    db.session.delete(member)
    db.session.commit()
    flash("Member removed.")
    return redirect(url_for("teams.team_detail", team_id=team.id))


@team_bp.post("/invitations/<int:invitation_id>/accept")
@login_required
def accept_invitation_post(invitation_id):
    invitation = Invitation.query.get_or_404(invitation_id)
    if invitation.to_user_id != current_user().id:
        raise ValidationError("That invitation is not for you.")
    accept_invitation(invitation, current_user())
    flash("Invitation accepted.")
    return redirect(url_for("main.dashboard"))


@team_bp.post("/invitations/<int:invitation_id>/decline")
@login_required
def decline_invitation_post(invitation_id):
    invitation = Invitation.query.get_or_404(invitation_id)
    if invitation.to_user_id != current_user().id:
        raise ValidationError("That invitation is not for you.")
    invitation.status = "declined"
    db.session.commit()
    flash("Invitation declined.")
    return redirect(url_for("main.dashboard"))


@team_bp.get("/api/teams")
@login_required
def api_teams():
    return success({"teams": [_team_dict(t) for t in Team.query.all()]})
