"""Seed data, run once when the database is empty (see app.py).

12 players, 9 matches, 4 teams, 10 venues. The admin login is
aarav@example.com / Password123.
"""

from database.db import db
from database.models import (
    Connection, Invitation, Match, MatchParticipant, Message, Notification,
    Profile, Review, Sport, Team, TeamMember, User, Venue,
)
from services.auth_service import hash_password

SPORTS = ["Football", "Cricket", "Badminton", "Basketball", "Tennis"]

PLAYERS = [
    # name, email, admin, city, location, skill, time, sports, age, bio
    ("Aarav Sharma", "aarav@example.com", True, "Mumbai", "Andheri West",
     "Advanced", "Evening", ["Football"], 24,
     "Midfielder looking for a competitive weekend side."),
    ("Karan Mehta", "karan@example.com", False, "Mumbai", "Bandra",
     "Advanced", "Evening", ["Football", "Basketball"], 26,
     "Striker and weekend hoop shooter."),
    ("Priya Nair", "priya@example.com", False, "Bengaluru", "Koramangala",
     "Intermediate", "Morning", ["Badminton"], 23,
     "Badminton player, free most mornings."),
    ("Rohit Kumar", "rohit@example.com", False, "Delhi", "Lodhi Colony",
     "Intermediate", "Evening", ["Cricket"], 27,
     "Opening batsman, looking for a Sunday league team."),
    ("Sneha Patel", "sneha@example.com", False, "Pune", "Baner",
     "Beginner", "Morning", ["Tennis"], 22,
     "Learning tennis, keen to rally with patient partners."),
    ("Vikram Singh", "vikram@example.com", False, "Delhi", "Saket",
     "Advanced", "Evening", ["Cricket", "Football"], 29,
     "All-rounder, captained my college cricket team."),
    ("Ananya Iyer", "ananya@example.com", False, "Chennai", "Adyar",
     "Intermediate", "Morning", ["Badminton", "Tennis"], 25,
     "Racquet sports, doubles preferred."),
    ("Arjun Reddy", "arjun@example.com", False, "Hyderabad", "Gachibowli",
     "Beginner", "Evening", ["Cricket"], 21,
     "New to the city, looking for a friendly cricket group."),
    ("Kavya Desai", "kavya@example.com", False, "Mumbai", "Powai",
     "Intermediate", "Evening", ["Basketball"], 24,
     "Point guard, plays twice a week."),
    ("Nikhil Gupta", "nikhil@example.com", False, "Bengaluru", "HSR Layout",
     "Beginner", "Morning", ["Football"], 23,
     "Casual footballer, happy to play any position."),
    ("Meera Joshi", "meera@example.com", False, "Pune", "Kothrud",
     "Advanced", "Morning", ["Badminton"], 28,
     "State-level junior, now playing socially."),
    ("Aditya Rao", "aditya@example.com", False, "Hyderabad", "Banjara Hills",
     "Intermediate", "Evening", ["Tennis", "Basketball"], 26,
     "Evening player, up for tennis or 3v3 basketball."),
]

VENUES = [
    ("Andheri Sports Complex", "Football", "Mumbai", "Veera Desai Road, Andheri West", 19.136, 72.829, 1200, 4.5),
    ("Wankhede Practice Grounds", "Cricket", "Mumbai", "D Road, Churchgate", 18.938, 72.825, 2000, 4.7),
    ("Koramangala Indoor Arena", "Badminton", "Bengaluru", "80 Feet Road, Koramangala", 12.935, 77.624, 400, 4.6),
    ("Cubbon Park Courts", "Tennis", "Bengaluru", "Cubbon Park, Central Bengaluru", 12.976, 77.592, 600, 4.3),
    ("Lodhi Gardens Sports Club", "Cricket", "Delhi", "Lodhi Road, New Delhi", 28.593, 77.221, 1500, 4.4),
    ("Siri Fort Sports Complex", "Basketball", "Delhi", "August Kranti Marg, Siri Fort", 28.555, 77.214, 500, 4.2),
    ("Gachibowli Stadium", "Football", "Hyderabad", "Gachibowli, Hyderabad", 17.444, 78.349, 1000, 4.5),
    ("Banjara Hills Badminton Centre", "Badminton", "Hyderabad", "Road 12, Banjara Hills", 17.423, 78.448, 350, 4.6),
    ("Balewadi Stadium", "Football", "Pune", "Baner Road, Balewadi", 18.578, 73.765, 900, 4.4),
    ("Anna University Grounds", "Cricket", "Chennai", "Sardar Patel Road, Guindy", 13.011, 80.235, 800, 4.1),
]

MATCHES = [
    # title, sport, city, venue idx, date, time, max, skill, organiser idx, desc
    ("Saturday Football — 7-a-side", "Football", "Mumbai", 0, "2026-12-19", "18:00", 14, "Intermediate", 0, "Weekly 7-a-side, bibs provided."),
    ("Sunday League Cricket", "Cricket", "Delhi", 4, "2026-12-20", "07:00", 22, "Any", 3, "20-over game, bring whites."),
    ("Morning Badminton Doubles", "Badminton", "Bengaluru", 2, "2026-12-19", "07:30", 8, "Intermediate", 2, "Doubles rotation, all levels welcome."),
    ("Evening Basketball 3v3", "Basketball", "Mumbai", 5, "2026-12-20", "19:00", 6, "Any", 8, "Half-court 3v3, winners stay on."),
    ("Tennis Singles Ladder", "Tennis", "Pune", 3, "2026-12-21", "07:00", 4, "Beginner", 4, "Friendly ladder, one set each."),
    ("Friday Night Football", "Football", "Hyderabad", 6, "2026-12-25", "20:00", 14, "Advanced", 0, "Competitive 7-a-side under lights."),
    ("Weekend Cricket Nets + Game", "Cricket", "Chennai", 9, "2026-12-26", "06:30", 22, "Beginner", 5, "Nets first, then a short game."),
    ("Badminton Mixed Doubles", "Badminton", "Hyderabad", 7, "2026-12-27", "08:00", 8, "Intermediate", 10, "Mixed doubles, bring your own racquet."),
    ("Basketball Pickup Run", "Basketball", "Delhi", 5, "2026-12-27", "18:00", 10, "Any", 11, "Open pickup run, all welcome."),
]

TEAMS = [
    # name, sport, city, captain idx, member idxs, description
    ("Mumbai Strikers", "Football", "Mumbai", 0, [0, 1, 9], "Weekend football side, Andheri based."),
    ("Delhi Capitals XI", "Cricket", "Delhi", 3, [3, 5, 7], "Sunday league cricket team."),
    ("Bengaluru Smashers", "Badminton", "Bengaluru", 2, [2, 6, 10], "Morning badminton club."),
    ("Hyderabad Hoopers", "Basketball", "Hyderabad", 8, [8, 11, 1], "Evening basketball crew."),
]


def seed_data():
    if User.query.first():
        return
    sports = {}
    for name in SPORTS:
        sport = Sport(name=name)
        db.session.add(sport)
        sports[name] = sport
    db.session.flush()

    venues = []
    for row in VENUES:
        venue = Venue(
            name=row[0], sport=row[1], city=row[2], address=row[3],
            latitude=row[4], longitude=row[5], price_per_hour=row[6],
            rating=row[7],
        )
        db.session.add(venue)
        venues.append(venue)
    db.session.flush()

    users = []
    for row in PLAYERS:
        (name, email, admin, city, location, skill, time, sport_names,
         age, bio) = row
        user = User(
            email=email, password_hash=hash_password("Password123"),
            is_admin=admin,
        )
        db.session.add(user)
        db.session.flush()
        profile = Profile(
            user_id=user.id, name=name, age=age, city=city,
            location=location, skill_level=skill, preferred_time=time,
            bio=bio,
        )
        profile.sports = [sports[s] for s in sport_names]
        db.session.add(profile)
        users.append(user)
    db.session.flush()

    matches = []
    for row in MATCHES:
        (title, sport, city, venue_idx, date, time, max_players, skill,
         organiser_idx, desc) = row
        match = Match(
            title=title, sport=sport, city=city,
            venue_id=venues[venue_idx].id,
            venue_name=venues[venue_idx].name,
            date=date, time=time, max_players=max_players,
            skill_required=skill, description=desc,
            organiser_id=users[organiser_idx].id,
        )
        db.session.add(match)
        db.session.flush()
        db.session.add(
            MatchParticipant(
                match_id=match.id, user_id=users[organiser_idx].id,
                status="approved",
            )
        )
        matches.append(match)
    # A few approved participants so matches are not empty.
    for match_idx, user_idx in [(0, 1), (0, 9), (1, 5), (2, 6), (3, 11)]:
        db.session.add(
            MatchParticipant(
                match_id=matches[match_idx].id,
                user_id=users[user_idx].id, status="approved",
            )
        )

    teams = []
    for name, sport, city, captain_idx, member_idxs, desc in TEAMS:
        team = Team(
            name=name, sport=sport, city=city,
            captain_id=users[captain_idx].id, description=desc,
        )
        db.session.add(team)
        db.session.flush()
        for idx in member_idxs:
            db.session.add(
                TeamMember(
                    team_id=team.id, user_id=users[idx].id,
                    role="captain" if idx == captain_idx else "member",
                )
            )
        teams.append(team)

    db.session.add(
        Connection(from_user_id=users[0].id, to_user_id=users[1].id,
                   status="accepted")
    )
    db.session.add(
        Connection(from_user_id=users[2].id, to_user_id=users[0].id,
                   status="pending")
    )
    db.session.add(
        Invitation(
            kind="team", team_id=teams[0].id,
            from_user_id=users[0].id, to_user_id=users[9].id,
        )
    )
    db.session.add(
        Review(reviewer_id=users[1].id, player_id=users[0].id, rating=5,
               comment="Great midfielder, always on time.")
    )
    db.session.add(
        Review(reviewer_id=users[5].id, player_id=users[3].id, rating=4,
               comment="Solid opener, good team player.")
    )
    db.session.add(
        Notification(
            user_id=users[0].id, title="Welcome to PlayMatch",
            body="Your profile is live. Discover players and join a match.",
        )
    )
    db.session.add(
        Notification(
            user_id=users[0].id, title="New connection request",
            body="Priya Nair wants to connect with you.",
        )
    )
    db.session.add(
        Message(
            sender_id=users[1].id, match_id=matches[0].id,
            content="See you on Saturday — I'll bring the bibs.",
        )
    )
    db.session.commit()
