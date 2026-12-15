from flask import (
    Blueprint, flash, redirect, render_template, request, url_for,
)

from database.db import db
from database.models import Connection, Notification, Report, Review, User
from routes.helpers import (
    current_user, json_body, login_required, profile_dict, success,
    user_dict,
)
from services.matching_service import compatibility_score, recommended_players
from services.validation import ValidationError, require_int, require_str

player_bp = Blueprint("players", __name__)


def _filter_players(user, sport=None, city=None, skill=None, q=None):
    players = User.query.filter(
        User.id != user.id, User.is_blocked.is_(False)
    ).all()
    # Filtering on the profile relationship is clearer in Python here;
    # the player set is small and the score needs the profile anyway.
    out = []
    for candidate in players:
        profile = candidate.profile
        if profile is None:
            continue
        if sport and sport not in [s.name for s in profile.sports]:
            continue
        if city and profile.city.lower() != city.lower():
            continue
        if skill and profile.skill_level != skill:
            continue
        if q and q.lower() not in profile.name.lower():
            continue
        out.append(candidate)
    return out


@player_bp.get("/discover")
@login_required
def discover():
    user = current_user()
    players = _filter_players(
        user,
        sport=request.args.get("sport") or None,
        city=request.args.get("city") or None,
        skill=request.args.get("skill") or None,
        q=request.args.get("q") or None,
    )
    ranked = recommended_players(user, players)
    cities = sorted({p.profile.city for p in players if p.profile})
    return render_template(
        "discover.html", ranked=ranked, cities=cities,
        sport=request.args.get("sport", ""),
        city=request.args.get("city", ""),
        skill=request.args.get("skill", ""),
        q=request.args.get("q", ""),
    )


@player_bp.get("/players")
@login_required
def players_list():
    return redirect(url_for("players.discover"))


@player_bp.get("/players/<int:user_id>")
@login_required
def player_detail(user_id):
    me = current_user()
    player = User.query.get_or_404(user_id)
    score, reasons = compatibility_score(me.profile, player.profile)
    reviews = Review.query.filter_by(player_id=user_id).all()
    avg = (
        round(sum(r.rating for r in reviews) / len(reviews), 1)
        if reviews else None
    )
    connection = Connection.query.filter(
        ((Connection.from_user_id == me.id)
         & (Connection.to_user_id == user_id))
        | ((Connection.from_user_id == user_id)
           & (Connection.to_user_id == me.id))
    ).first()
    return render_template(
        "player.html", player=player, score=score, reasons=reasons,
        reviews=reviews, avg_rating=avg, connection=connection,
    )


@player_bp.post("/players/<int:user_id>/connect")
@login_required
def connect(user_id):
    me = current_user()
    if user_id == me.id:
        raise ValidationError("You cannot connect with yourself.")
    target = User.query.get_or_404(user_id)
    existing = Connection.query.filter(
        ((Connection.from_user_id == me.id)
         & (Connection.to_user_id == user_id))
        | ((Connection.from_user_id == user_id)
           & (Connection.to_user_id == me.id))
    ).first()
    if existing:
        raise ValidationError("A connection already exists.")
    db.session.add(
        Connection(from_user_id=me.id, to_user_id=user_id)
    )
    db.session.add(
        Notification(
            user_id=user_id, title="New connection request",
            body=f"{me.profile.name} wants to connect with you.",
        )
    )
    db.session.commit()
    flash(f"Connection request sent to {target.profile.name}.")
    return redirect(url_for("players.player_detail", user_id=user_id))


@player_bp.post("/connections/<int:connection_id>/accept")
@login_required
def accept_connection(connection_id):
    me = current_user()
    connection = Connection.query.get_or_404(connection_id)
    if connection.to_user_id != me.id:
        raise ValidationError("That request is not for you.")
    connection.status = "accepted"
    db.session.commit()
    flash("Connection accepted.")
    return redirect(url_for("main.dashboard"))


@player_bp.post("/players/<int:user_id>/review")
@login_required
def add_review(user_id):
    me = current_user()
    if user_id == me.id:
        raise ValidationError("You cannot review yourself.")
    rating = require_int(int(request.form.get("rating", 0)), "Rating", 1, 5)
    comment = require_str(request.form.get("comment", ""), "Review", 0, 500)
    db.session.add(
        Review(reviewer_id=me.id, player_id=user_id,
               rating=rating, comment=comment)
    )
    db.session.commit()
    flash("Review added.")
    return redirect(url_for("players.player_detail", user_id=user_id))


@player_bp.post("/players/<int:user_id>/report")
@login_required
def report_player(user_id):
    me = current_user()
    reason = require_str(request.form.get("reason", ""), "Reason", 1, 500)
    db.session.add(
        Report(reporter_id=me.id, target_user_id=user_id, reason=reason)
    )
    db.session.commit()
    flash("Report sent to the admin team.")
    return redirect(url_for("players.player_detail", user_id=user_id))


@player_bp.get("/api/players")
@login_required
def api_players():
    me = current_user()
    players = _filter_players(
        me,
        sport=request.args.get("sport") or None,
        city=request.args.get("city") or None,
        skill=request.args.get("skill") or None,
        q=request.args.get("q") or None,
    )
    ranked = recommended_players(me, players)
    return success({
        "players": [
            {**user_dict(candidate), "score": score, "reasons": reasons}
            for score, reasons, candidate in ranked
        ],
        "count": len(ranked),
    })


@player_bp.get("/api/players/<int:user_id>")
@login_required
def api_player(user_id):
    me = current_user()
    player = User.query.get_or_404(user_id)
    score, reasons = compatibility_score(me.profile, player.profile)
    return success({**user_dict(player), "score": score, "reasons": reasons})
