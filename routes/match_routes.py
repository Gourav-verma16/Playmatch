from flask import (
    Blueprint, flash, redirect, render_template, request, url_for,
)

from database.db import db
from database.models import (
    Invitation, Match, MatchParticipant, Notification, User, Venue,
)
from routes.helpers import (
    current_user, json_body, login_required, success,
)
from services.match_service import (
    approved_count, cancel_match, create_match, decide_participant,
    join_match,
)
from services.validation import (
    ValidationError, require_choice, require_date, require_int,
    require_str,
)
from services import validation

match_bp = Blueprint("matches", __name__)

SKILLS = ["Any", "Beginner", "Intermediate", "Advanced"]
SPORTS = ["Football", "Cricket", "Badminton", "Basketball", "Tennis"]


def _match_data(form_or_json):
    get = form_or_json.get
    venue_id = get("venue_id")
    venue = Venue.query.get(int(venue_id)) if venue_id else None
    return {
        "title": require_str(get("title", ""), "Title", 1, 120),
        "sport": require_choice(get("sport", ""), "Sport", SPORTS),
        "city": require_str(get("city", ""), "City", 1, 80),
        "venue_id": venue.id if venue else None,
        "venue_name": venue.name if venue else get("venue_name", ""),
        "date": require_date(get("date", "")),
        "time": require_str(get("time", ""), "Time", 5, 5),
        "max_players": require_int(int(get("max_players", 10) or 10),
                                   "Max players", 2, 50),
        "skill_required": require_choice(
            get("skill_required", "Any"), "Skill level", SKILLS
        ),
        "description": get("description", "")[:500],
    }


def _match_dict(match):
    return {
        "id": match.id, "title": match.title, "sport": match.sport,
        "city": match.city, "venue_id": match.venue_id,
        "venue_name": match.venue_name, "date": match.date,
        "time": match.time, "max_players": match.max_players,
        "skill_required": match.skill_required,
        "description": match.description, "status": match.status,
        "organiser_id": match.organiser_id,
        "approved": approved_count(match),
        "organiser": match.organiser.profile.name
        if match.organiser and match.organiser.profile else "",
    }


@match_bp.get("/matches")
@login_required
def matches_list():
    sport = request.args.get("sport") or None
    city = request.args.get("city") or None
    query = Match.query.filter(Match.status == "open").order_by(
        Match.date, Match.time
    )
    if sport:
        query = query.filter_by(sport=sport)
    if city:
        query = query.filter(Match.city.ilike(f"%{city}%"))
    return render_template(
        "matches.html", matches=query.all(), sport=sport or "",
        city=city or "",
    )


@match_bp.get("/matches/<int:match_id>")
@login_required
def match_detail(match_id):
    match = Match.query.get_or_404(match_id)
    me = current_user()
    mine = MatchParticipant.query.filter_by(
        match_id=match.id, user_id=me.id
    ).first()
    return render_template(
        "match.html", match=match, mine=mine, me=me,
        approved=approved_count(match),
    )


@match_bp.get("/matches/new")
@login_required
def create_match_page():
    return render_template(
        "create_match.html", venues=Venue.query.all(), sports=SPORTS,
        skills=SKILLS,
    )


@match_bp.post("/matches/new")
@login_required
def create_match_post():
    match = create_match(current_user(), _match_data(request.form))
    flash("Match created.")
    return redirect(url_for("matches.match_detail", match_id=match.id))


@match_bp.get("/matches/<int:match_id>/edit")
@login_required
def edit_match_page(match_id):
    match = Match.query.get_or_404(match_id)
    if match.organiser_id != current_user().id:
        raise ValidationError("Only the organiser can edit this match.")
    return render_template(
        "create_match.html", match=match, venues=Venue.query.all(),
        sports=SPORTS, skills=SKILLS,
    )


@match_bp.post("/matches/<int:match_id>/edit")
@login_required
def edit_match_post(match_id):
    match = Match.query.get_or_404(match_id)
    if match.organiser_id != current_user().id:
        raise ValidationError("Only the organiser can edit this match.")
    data = _match_data(request.form)
    for key, value in data.items():
        setattr(match, key, value)
    db.session.commit()
    flash("Match updated.")
    return redirect(url_for("matches.match_detail", match_id=match.id))


@match_bp.post("/matches/<int:match_id>/join")
@login_required
def join_match_post(match_id):
    match = Match.query.get_or_404(match_id)
    join_match(current_user(), match)
    flash("Join request sent. The organiser will approve it.")
    return redirect(url_for("matches.match_detail", match_id=match.id))


@match_bp.post("/matches/<int:match_id>/participants/<int:participant_id>/approve")
@login_required
def approve_participant(match_id, participant_id):
    match = Match.query.get_or_404(match_id)
    if match.organiser_id != current_user().id:
        raise ValidationError("Only the organiser can approve players.")
    participant = MatchParticipant.query.get_or_404(participant_id)
    decide_participant(match, participant, True)
    flash("Player approved.")
    return redirect(url_for("matches.match_detail", match_id=match.id))


@match_bp.post("/matches/<int:match_id>/participants/<int:participant_id>/reject")
@login_required
def reject_participant(match_id, participant_id):
    match = Match.query.get_or_404(match_id)
    if match.organiser_id != current_user().id:
        raise ValidationError("Only the organiser can decline players.")
    participant = MatchParticipant.query.get_or_404(participant_id)
    decide_participant(match, participant, False)
    flash("Player declined.")
    return redirect(url_for("matches.match_detail", match_id=match.id))


@match_bp.post("/matches/<int:match_id>/cancel")
@login_required
def cancel_match_post(match_id):
    match = Match.query.get_or_404(match_id)
    if match.organiser_id != current_user().id:
        raise ValidationError("Only the organiser can cancel this match.")
    cancel_match(match)
    flash("Match cancelled.")
    return redirect(url_for("matches.matches_list"))


@match_bp.post("/matches/<int:match_id>/invite")
@login_required
def invite_to_match(match_id):
    match = Match.query.get_or_404(match_id)
    me = current_user()
    to_user_id = int(request.form.get("user_id", 0))
    target = User.query.get_or_404(to_user_id)
    db.session.add(
        Invitation(kind="match", match_id=match.id,
                   from_user_id=me.id, to_user_id=target.id)
    )
    db.session.add(
        Notification(
            user_id=target.id, title="Match invitation",
            body=f"{me.profile.name} invited you to {match.title}.",
        )
    )
    db.session.commit()
    flash(f"Invitation sent to {target.profile.name}.")
    return redirect(url_for("matches.match_detail", match_id=match.id))


@match_bp.get("/api/matches")
@login_required
def api_matches():
    query = Match.query.filter(Match.status == "open").order_by(
        Match.date, Match.time
    )
    if request.args.get("sport"):
        query = query.filter_by(sport=request.args["sport"])
    if request.args.get("city"):
        query = query.filter(Match.city.ilike(f"%{request.args['city']}%"))
    return success({"matches": [_match_dict(m) for m in query.all()]})


@match_bp.post("/api/matches")
@login_required
def api_create_match():
    match = create_match(current_user(), _match_data(json_body()))
    return success(_match_dict(match), 201)


@match_bp.post("/api/matches/<int:match_id>/join")
@login_required
def api_join_match(match_id):
    match = Match.query.get_or_404(match_id)
    participant = join_match(current_user(), match)
    return success({"id": participant.id, "status": participant.status})
