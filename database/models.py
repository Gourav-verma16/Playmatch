from datetime import datetime, timezone

from database.db import db


def utc_now():
    return datetime.now(timezone.utc)


profile_sports = db.Table(
    "profile_sports",
    db.Column("profile_id", db.Integer, db.ForeignKey("profile.id"), primary_key=True),
    db.Column("sport_id", db.Integer, db.ForeignKey("sport.id"), primary_key=True),
)


class User(db.Model):
    """An account. Profile data lives on Profile, not here."""

    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(200), nullable=False)
    is_admin = db.Column(db.Boolean, nullable=False, default=False)
    is_blocked = db.Column(db.Boolean, nullable=False, default=False)
    created_at = db.Column(db.DateTime, nullable=False, default=utc_now)

    profile = db.relationship(
        "Profile", back_populates="user", uselist=False,
        cascade="all, delete-orphan",
    )


class Profile(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer, db.ForeignKey("user.id"), nullable=False, unique=True
    )
    name = db.Column(db.String(80), nullable=False)
    age = db.Column(db.Integer, nullable=True)
    city = db.Column(db.String(80), nullable=False, default="")
    location = db.Column(db.String(120), nullable=False, default="")
    skill_level = db.Column(db.String(20), nullable=False, default="Beginner")
    preferred_time = db.Column(db.String(20), nullable=False, default="Evening")
    bio = db.Column(db.Text, nullable=False, default="")
    photo_url = db.Column(db.String(300), nullable=False, default="")
    created_at = db.Column(db.DateTime, nullable=False, default=utc_now)

    user = db.relationship("User", back_populates="profile")
    sports = db.relationship(
        "Sport", secondary=profile_sports, back_populates="players"
    )


class Sport(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(40), unique=True, nullable=False)

    players = db.relationship(
        "Profile", secondary=profile_sports, back_populates="sports"
    )


class Venue(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    sport = db.Column(db.String(40), nullable=False)
    city = db.Column(db.String(80), nullable=False)
    address = db.Column(db.String(200), nullable=False, default="")
    latitude = db.Column(db.Float, nullable=True)
    longitude = db.Column(db.Float, nullable=True)
    price_per_hour = db.Column(db.Integer, nullable=True)
    rating = db.Column(db.Float, nullable=False, default=0.0)
    created_at = db.Column(db.DateTime, nullable=False, default=utc_now)


class Match(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(120), nullable=False)
    sport = db.Column(db.String(40), nullable=False)
    city = db.Column(db.String(80), nullable=False, default="")
    venue_id = db.Column(db.Integer, db.ForeignKey("venue.id"), nullable=True)
    venue_name = db.Column(db.String(120), nullable=False, default="")
    date = db.Column(db.String(10), nullable=False)  # YYYY-MM-DD
    time = db.Column(db.String(5), nullable=False)   # HH:MM
    max_players = db.Column(db.Integer, nullable=False, default=10)
    skill_required = db.Column(db.String(20), nullable=False, default="Any")
    description = db.Column(db.Text, nullable=False, default="")
    status = db.Column(db.String(20), nullable=False, default="open")
    organiser_id = db.Column(
        db.Integer, db.ForeignKey("user.id"), nullable=False
    )
    created_at = db.Column(db.DateTime, nullable=False, default=utc_now)

    venue = db.relationship("Venue")
    organiser = db.relationship("User", foreign_keys=[organiser_id])
    participants = db.relationship(
        "MatchParticipant", back_populates="match",
        cascade="all, delete-orphan",
    )


class MatchParticipant(db.Model):
    __table_args__ = (
        db.UniqueConstraint("match_id", "user_id", name="uq_match_user"),
    )
    id = db.Column(db.Integer, primary_key=True)
    match_id = db.Column(db.Integer, db.ForeignKey("match.id"), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    # pending | approved | rejected
    status = db.Column(db.String(20), nullable=False, default="pending")
    created_at = db.Column(db.DateTime, nullable=False, default=utc_now)

    match = db.relationship("Match", back_populates="participants")
    user = db.relationship("User")


class Team(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    sport = db.Column(db.String(40), nullable=False)
    city = db.Column(db.String(80), nullable=False, default="")
    description = db.Column(db.Text, nullable=False, default="")
    captain_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    created_at = db.Column(db.DateTime, nullable=False, default=utc_now)

    captain = db.relationship("User", foreign_keys=[captain_id])
    members = db.relationship(
        "TeamMember", back_populates="team", cascade="all, delete-orphan"
    )


class TeamMember(db.Model):
    __table_args__ = (
        db.UniqueConstraint("team_id", "user_id", name="uq_team_user"),
    )
    id = db.Column(db.Integer, primary_key=True)
    team_id = db.Column(db.Integer, db.ForeignKey("team.id"), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    role = db.Column(db.String(20), nullable=False, default="member")
    created_at = db.Column(db.DateTime, nullable=False, default=utc_now)

    team = db.relationship("Team", back_populates="members")
    user = db.relationship("User")


class Invitation(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    kind = db.Column(db.String(20), nullable=False)  # team | match
    team_id = db.Column(db.Integer, db.ForeignKey("team.id"), nullable=True)
    match_id = db.Column(db.Integer, db.ForeignKey("match.id"), nullable=True)
    from_user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    to_user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    # pending | accepted | declined
    status = db.Column(db.String(20), nullable=False, default="pending")
    created_at = db.Column(db.DateTime, nullable=False, default=utc_now)

    team = db.relationship("Team")
    match = db.relationship("Match")
    from_user = db.relationship("User", foreign_keys=[from_user_id])
    to_user = db.relationship("User", foreign_keys=[to_user_id])


class Connection(db.Model):
    __table_args__ = (
        db.UniqueConstraint("from_user_id", "to_user_id", name="uq_connection"),
    )
    id = db.Column(db.Integer, primary_key=True)
    from_user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    to_user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    # pending | accepted | declined
    status = db.Column(db.String(20), nullable=False, default="pending")
    created_at = db.Column(db.DateTime, nullable=False, default=utc_now)

    from_user = db.relationship("User", foreign_keys=[from_user_id])
    to_user = db.relationship("User", foreign_keys=[to_user_id])


class Message(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    sender_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    match_id = db.Column(db.Integer, db.ForeignKey("match.id"), nullable=True)
    receiver_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=True)
    content = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, nullable=False, default=utc_now)

    sender = db.relationship("User", foreign_keys=[sender_id])
    match = db.relationship("Match")


class Notification(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    title = db.Column(db.String(120), nullable=False)
    body = db.Column(db.Text, nullable=False, default="")
    is_read = db.Column(db.Boolean, nullable=False, default=False)
    created_at = db.Column(db.DateTime, nullable=False, default=utc_now)

    user = db.relationship("User")


class Review(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    reviewer_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    player_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    rating = db.Column(db.Integer, nullable=False)  # 1-5
    comment = db.Column(db.Text, nullable=False, default="")
    created_at = db.Column(db.DateTime, nullable=False, default=utc_now)

    reviewer = db.relationship("User", foreign_keys=[reviewer_id])
    player = db.relationship("User", foreign_keys=[player_id])


class Report(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    reporter_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    target_user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=True)
    target_match_id = db.Column(db.Integer, db.ForeignKey("match.id"), nullable=True)
    reason = db.Column(db.Text, nullable=False)
    # open | reviewed | dismissed
    status = db.Column(db.String(20), nullable=False, default="open")
    created_at = db.Column(db.DateTime, nullable=False, default=utc_now)

    reporter = db.relationship("User", foreign_keys=[reporter_id])
    target_user = db.relationship("User", foreign_keys=[target_user_id])
    target_match = db.relationship("Match")
