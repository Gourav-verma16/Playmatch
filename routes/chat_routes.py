from flask import Blueprint, render_template, request

from database.models import Match, MatchParticipant, Message, User
from routes.helpers import current_user, json_body, login_required, success
from services.chat_service import (
    direct_messages, match_messages, send_message,
)
from services.validation import ValidationError

chat_bp = Blueprint("chat", __name__)


def _message_dict(message):
    return {
        "id": message.id,
        "sender_id": message.sender_id,
        "sender": message.sender.profile.name if message.sender.profile else "",
        "match_id": message.match_id,
        "receiver_id": message.receiver_id,
        "content": message.content,
        "created_at": message.created_at.isoformat(),
    }


@chat_bp.get("/chat")
@login_required
def chat_index():
    me = current_user()
    my_matches = (
        Match.query.join(
            MatchParticipant, MatchParticipant.match_id == Match.id
        )
        .filter(
            MatchParticipant.user_id == me.id,
            MatchParticipant.status == "approved",
        )
        .all()
    )
    return render_template("chat.html", my_matches=my_matches, match=None,
                           other=None, messages=[])


@chat_bp.get("/chat/match/<int:match_id>")
@login_required
def chat_match(match_id):
    me = current_user()
    match = Match.query.get_or_404(match_id)
    member = MatchParticipant.query.filter_by(
        match_id=match.id, user_id=me.id, status="approved"
    ).first()
    if not member:
        raise ValidationError("Join this match before using its chat.")
    my_matches = (
        Match.query.join(
            MatchParticipant, MatchParticipant.match_id == Match.id
        )
        .filter(
            MatchParticipant.user_id == me.id,
            MatchParticipant.status == "approved",
        )
        .all()
    )
    return render_template(
        "chat.html", my_matches=my_matches, match=match, other=None,
        messages=match_messages(match.id),
    )


@chat_bp.get("/chat/user/<int:user_id>")
@login_required
def chat_user(user_id):
    me = current_user()
    other = User.query.get_or_404(user_id)
    my_matches = (
        Match.query.join(
            MatchParticipant, MatchParticipant.match_id == Match.id
        )
        .filter(
            MatchParticipant.user_id == me.id,
            MatchParticipant.status == "approved",
        )
        .all()
    )
    return render_template(
        "chat.html", my_matches=my_matches, match=None, other=other,
        messages=direct_messages(me.id, other.id),
    )


@chat_bp.get("/api/chat/match/<int:match_id>")
@login_required
def api_match_messages(match_id):
    Match.query.get_or_404(match_id)
    return success({
        "messages": [_message_dict(m) for m in match_messages(match_id)]
    })


@chat_bp.post("/api/chat/match/<int:match_id>")
@login_required
def api_send_match_message(match_id):
    match = Match.query.get_or_404(match_id)
    me = current_user()
    member = MatchParticipant.query.filter_by(
        match_id=match.id, user_id=me.id, status="approved"
    ).first()
    if not member:
        raise ValidationError("Join this match before using its chat.")
    message = send_message(me, json_body().get("content", ""),
                           match_id=match.id)
    return success(_message_dict(message), 201)


@chat_bp.get("/api/chat/user/<int:user_id>")
@login_required
def api_direct_messages(user_id):
    User.query.get_or_404(user_id)
    me = current_user()
    return success({
        "messages": [
            _message_dict(m) for m in direct_messages(me.id, user_id)
        ]
    })


@chat_bp.post("/api/chat/user/<int:user_id>")
@login_required
def api_send_direct_message(user_id):
    User.query.get_or_404(user_id)
    message = send_message(
        current_user(), json_body().get("content", ""),
        receiver_id=user_id,
    )
    return success(_message_dict(message), 201)
