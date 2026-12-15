from flask import (
    Blueprint, current_app, flash, redirect, render_template, request,
    session, url_for,
)

from database.db import db
from database.models import (
    Connection, Invitation, Match, MatchParticipant, Notification, Sport,
    Team, TeamMember, User, Venue,
)
from routes.helpers import current_user, login_required, success
from services.matching_service import recommended_players
from services.validation import require_choice, require_int, require_str

main_bp = Blueprint("main", __name__)

SKILLS = ["Beginner", "Intermediate", "Advanced"]
TIMES = ["Morning", "Afternoon", "Evening"]
SPORT_NAMES = ["Football", "Cricket", "Badminton", "Basketball", "Tennis"]


@main_bp.app_context_processor
def shared_template_data():
    user = current_user()
    unread = 0
    if user:
        unread = Notification.query.filter_by(
            user_id=user.id, is_read=False
        ).count()
    return {"current_user_obj": user, "unread_count": unread,
            "sports": SPORT_NAMES}


@main_bp.get("/")
def index():
    if current_user():
        return redirect(url_for("main.dashboard"))
    return render_template(
        "index.html",
        players=User.query.count(),
        matches=Match.query.filter_by(status="open").count(),
        teams=Team.query.count(),
        venues=Venue.query.count(),
    )


@main_bp.get("/dashboard")
@login_required
def dashboard():
    user = current_user()
    upcoming = (
        Match.query.join(
            MatchParticipant, MatchParticipant.match_id == Match.id
        )
        .filter(
            MatchParticipant.user_id == user.id,
            MatchParticipant.status == "approved",
            Match.status == "open",
        )
        .order_by(Match.date, Match.time)
        .limit(5)
        .all()
    )
    others = User.query.filter(
        User.id != user.id, User.is_blocked.is_(False)
    ).all()
    recommended = recommended_players(user, others)[:4]
    invitations = Invitation.query.filter_by(
        to_user_id=user.id, status="pending"
    ).all()
    connections = Connection.query.filter(
        ((Connection.from_user_id == user.id)
         | (Connection.to_user_id == user.id)),
        Connection.status == "accepted",
    ).count()
    stats = {
        "upcoming": len(upcoming),
        "connections": connections,
        "matches_played": MatchParticipant.query.filter_by(
            user_id=user.id, status="approved"
        ).count(),
        "teams": TeamMember.query.filter_by(user_id=user.id).count(),
    }
    return render_template(
        "dashboard.html", user=user, upcoming=upcoming,
        recommended=recommended, invitations=invitations, stats=stats,
    )


@main_bp.get("/notifications")
@login_required
def notifications():
    user = current_user()
    notes = (
        Notification.query.filter_by(user_id=user.id)
        .order_by(Notification.created_at.desc(), Notification.id.desc())
        .limit(50)
        .all()
    )
    return render_template("notifications.html", notifications=notes)


@main_bp.post("/notifications/read")
@login_required
def notifications_read():
    user = current_user()
    Notification.query.filter_by(user_id=user.id, is_read=False).update(
        {"is_read": True}
    )
    db.session.commit()
    if request.is_json or request.headers.get("X-CSRF-Token"):
        return success({"read": True})
    flash("Notifications marked as read.")
    return redirect(url_for("main.notifications"))


@main_bp.get("/api/notifications")
@login_required
def api_notifications():
    user = current_user()
    notes = (
        Notification.query.filter_by(user_id=user.id)
        .order_by(Notification.created_at.desc(), Notification.id.desc())
        .limit(50)
        .all()
    )
    return success({
        "notifications": [
            {"id": n.id, "title": n.title, "body": n.body,
             "is_read": n.is_read,
             "created_at": n.created_at.isoformat()}
            for n in notes
        ],
        "unread": Notification.query.filter_by(
            user_id=user.id, is_read=False
        ).count(),
    })


@main_bp.get("/settings")
@login_required
def settings():
    return render_template(
        "settings.html", user=current_user(), skills=SKILLS, times=TIMES,
    )


@main_bp.post("/settings")
@login_required
def settings_save():
    user = current_user()
    profile = user.profile
    profile.name = require_str(request.form.get("name", ""), "Name", 1, 80)
    age = request.form.get("age", "").strip()
    profile.age = require_int(int(age), "Age", 10, 100) if age else None
    profile.city = require_str(request.form.get("city", ""), "City", 1, 80)
    profile.location = require_str(
        request.form.get("location", ""), "Location", 0, 120
    ) if request.form.get("location") else ""
    profile.skill_level = require_choice(
        request.form.get("skill_level", ""), "Skill level", SKILLS
    )
    profile.preferred_time = require_choice(
        request.form.get("preferred_time", ""), "Preferred time", TIMES
    )
    profile.bio = request.form.get("bio", "")[:500]
    profile.photo_url = request.form.get("photo_url", "")[:300]
    chosen = request.form.getlist("sports")
    profile.sports = Sport.query.filter(Sport.name.in_(chosen)).all()
    db.session.commit()
    flash("Profile updated.")
    return redirect(url_for("main.settings"))
