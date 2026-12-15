from flask import Blueprint, flash, redirect, render_template, url_for

from database.db import db
from database.models import Match, Report, User
from routes.helpers import admin_required, current_user, success

admin_bp = Blueprint("admin", __name__)


@admin_bp.get("/admin")
@admin_required
def admin_dashboard():
    return render_template(
        "admin.html",
        users=User.query.order_by(User.created_at.desc()).all(),
        matches=Match.query.order_by(Match.created_at.desc()).all(),
        reports=Report.query.filter_by(status="open").all(),
        stats={
            "users": User.query.count(),
            "matches": Match.query.count(),
            "open_reports": Report.query.filter_by(status="open").count(),
            "blocked": User.query.filter_by(is_blocked=True).count(),
        },
    )


@admin_bp.post("/admin/users/<int:user_id>/block")
@admin_required
def block_user(user_id):
    user = User.query.get_or_404(user_id)
    if user.id == current_user().id:
        flash("You cannot block yourself.")
        return redirect(url_for("admin.admin_dashboard"))
    user.is_blocked = True
    db.session.commit()
    flash(f"{user.email} blocked.")
    return redirect(url_for("admin.admin_dashboard"))


@admin_bp.post("/admin/users/<int:user_id>/unblock")
@admin_required
def unblock_user(user_id):
    user = User.query.get_or_404(user_id)
    user.is_blocked = False
    db.session.commit()
    flash(f"{user.email} unblocked.")
    return redirect(url_for("admin.admin_dashboard"))


@admin_bp.post("/admin/users/<int:user_id>/remove")
@admin_required
def remove_user(user_id):
    user = User.query.get_or_404(user_id)
    if user.id == current_user().id:
        flash("You cannot remove yourself.")
        return redirect(url_for("admin.admin_dashboard"))
    db.session.delete(user)
    db.session.commit()
    flash(f"{user.email} removed.")
    return redirect(url_for("admin.admin_dashboard"))


@admin_bp.post("/admin/matches/<int:match_id>/cancel")
@admin_required
def cancel_match_admin(match_id):
    match = Match.query.get_or_404(match_id)
    match.status = "cancelled"
    db.session.commit()
    flash("Match cancelled.")
    return redirect(url_for("admin.admin_dashboard"))


@admin_bp.post("/admin/reports/<int:report_id>/resolve")
@admin_required
def resolve_report(report_id):
    report = Report.query.get_or_404(report_id)
    report.status = "reviewed"
    db.session.commit()
    flash("Report marked as reviewed.")
    return redirect(url_for("admin.admin_dashboard"))


@admin_bp.get("/api/admin/stats")
@admin_required
def api_admin_stats():
    return success({
        "users": User.query.count(),
        "matches": Match.query.count(),
        "open_reports": Report.query.filter_by(status="open").count(),
        "blocked": User.query.filter_by(is_blocked=True).count(),
    })
