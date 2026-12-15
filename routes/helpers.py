from functools import wraps

from flask import jsonify, redirect, request, session, url_for

from database.models import User
from services.validation import ValidationError


def json_body():
    body = request.get_json(silent=True)
    if not isinstance(body, dict):
        raise ValidationError("Send a JSON object in the request body.")
    return body


def success(data, status=200):
    return jsonify({"ok": True, "data": data}), status


def current_user():
    user_id = session.get("user_id")
    if not user_id:
        return None
    return User.query.get(user_id)


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not current_user():
            if request.path.startswith("/api/"):
                return jsonify({"ok": False, "error": "Log in first."}), 401
            return redirect(url_for("auth.login", next=request.path))
        return view(*args, **kwargs)

    return wrapped


def admin_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        user = current_user()
        if not user:
            if request.path.startswith("/api/"):
                return jsonify({"ok": False, "error": "Log in first."}), 401
            return redirect(url_for("auth.login", next=request.path))
        if not user.is_admin:
            if request.path.startswith("/api/"):
                return jsonify({"ok": False, "error": "Admin only."}), 403
            return redirect(url_for("main.dashboard"))
        return view(*args, **kwargs)

    return wrapped


def profile_dict(profile):
    if profile is None:
        return None
    return {
        "id": profile.id,
        "user_id": profile.user_id,
        "name": profile.name,
        "age": profile.age,
        "city": profile.city,
        "location": profile.location,
        "skill_level": profile.skill_level,
        "preferred_time": profile.preferred_time,
        "bio": profile.bio,
        "photo_url": profile.photo_url,
        "sports": [sport.name for sport in profile.sports],
    }


def user_dict(user):
    return {
        "id": user.id,
        "email": user.email,
        "is_admin": user.is_admin,
        "is_blocked": user.is_blocked,
        "profile": profile_dict(user.profile),
    }
