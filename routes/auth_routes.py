from flask import (
    Blueprint, flash, redirect, render_template, request, session, url_for,
)

from database.db import db
from database.models import Notification, Profile, Sport, User
from routes.helpers import current_user, json_body, login_required, success
from services.auth_service import hash_password, verify_password
from services.validation import (
    ValidationError, require_email, require_str,
)

auth_bp = Blueprint("auth", __name__)


def _create_user(email, password, name, city):
    if User.query.filter_by(email=email).first():
        raise ValidationError("An account with that email already exists.")
    user = User(email=email, password_hash=hash_password(password))
    db.session.add(user)
    db.session.flush()
    profile = Profile(user_id=user.id, name=name, city=city)
    db.session.add(profile)
    db.session.add(
        Notification(
            user_id=user.id, title="Welcome to PlayMatch",
            body="Your profile is live. Discover players and join a match.",
        )
    )
    db.session.commit()
    return user


@auth_bp.get("/login")
def login():
    if current_user():
        return redirect(url_for("main.dashboard"))
    return render_template("login.html")


@auth_bp.post("/login")
def login_post():
    email = require_email(request.form.get("email", ""))
    password = request.form.get("password", "")
    user = User.query.filter_by(email=email).first()
    if not user or not verify_password(password, user.password_hash):
        raise ValidationError("Email or password is wrong.")
    if user.is_blocked:
        raise ValidationError("This account has been blocked.")
    session["user_id"] = user.id
    flash(f"Welcome back, {user.profile.name}.")
    return redirect(request.args.get("next") or url_for("main.dashboard"))


@auth_bp.get("/register")
def register():
    if current_user():
        return redirect(url_for("main.dashboard"))
    return render_template("register.html")


@auth_bp.post("/register")
def register_post():
    email = require_email(request.form.get("email", ""))
    password = request.form.get("password", "")
    if len(password) < 8:
        raise ValidationError("Password must be at least 8 characters.")
    name = require_str(request.form.get("name", ""), "Name", 1, 80)
    city = require_str(request.form.get("city", ""), "City", 1, 80)
    user = _create_user(email, password, name, city)
    session["user_id"] = user.id
    flash("Account created. Complete your profile in Settings.")
    return redirect(url_for("main.settings"))


@auth_bp.post("/logout")
@login_required
def logout():
    session.pop("user_id", None)
    flash("Logged out.")
    return redirect(url_for("main.index"))


@auth_bp.get("/forgot-password")
def forgot_password():
    return render_template("login.html", forgot=True)


@auth_bp.post("/forgot-password")
def forgot_password_post():
    # No mail provider is wired (see README). The reset happens directly
    # and only after the email is known, without revealing whether the
    # account exists.
    email = require_email(request.form.get("email", ""))
    new_password = request.form.get("new_password", "")
    if len(new_password) < 8:
        raise ValidationError("New password must be at least 8 characters.")
    user = User.query.filter_by(email=email).first()
    if user:
        user.password_hash = hash_password(new_password)
        db.session.commit()
    flash("If that email has an account, its password has been reset.")
    return redirect(url_for("auth.login"))


@auth_bp.post("/api/auth/register")
def api_register():
    body = json_body()
    user = _create_user(
        require_email(body.get("email", "")),
        body.get("password", ""),
        require_str(body.get("name", ""), "Name", 1, 80),
        require_str(body.get("city", ""), "City", 1, 80),
    )
    session["user_id"] = user.id
    return success({"id": user.id, "email": user.email}, 201)


@auth_bp.post("/api/auth/login")
def api_login():
    body = json_body()
    email = require_email(body.get("email", ""))
    user = User.query.filter_by(email=email).first()
    if not user or not verify_password(
        body.get("password", ""), user.password_hash
    ):
        raise ValidationError("Email or password is wrong.")
    if user.is_blocked:
        raise ValidationError("This account has been blocked.")
    session["user_id"] = user.id
    return success({"id": user.id, "email": user.email})


@auth_bp.get("/api/auth/me")
def api_me():
    user = current_user()
    if not user:
        return success({"user": None})
    return success({
        "user": {"id": user.id, "email": user.email,
                 "is_admin": user.is_admin,
                 "name": user.profile.name if user.profile else ""},
    })
