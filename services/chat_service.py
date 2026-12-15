from database.db import db
from database.models import Message, Notification
from services.validation import require_str


def send_message(sender, content, match_id=None, receiver_id=None):
    content = require_str(content, "Message", 1, 1000)
    message = Message(
        sender_id=sender.id, content=content,
        match_id=match_id, receiver_id=receiver_id,
    )
    db.session.add(message)
    if receiver_id:
        db.session.add(
            Notification(
                user_id=receiver_id,
                title="New message",
                body=f"{sender.profile.name}: {content[:80]}",
            )
        )
    db.session.commit()
    return message


def match_messages(match_id, limit=100):
    return (
        Message.query.filter_by(match_id=match_id)
        .order_by(Message.created_at.asc(), Message.id.asc())
        .limit(limit)
        .all()
    )


def direct_messages(user_a, user_b, limit=100):
    return (
        Message.query.filter(
            Message.receiver_id.isnot(None),
            (
                ((Message.sender_id == user_a) & (Message.receiver_id == user_b))
                | ((Message.sender_id == user_b) & (Message.receiver_id == user_a))
            ),
        )
        .order_by(Message.created_at.asc(), Message.id.asc())
        .limit(limit)
        .all()
    )
