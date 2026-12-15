from flask import Blueprint, render_template, request

from database.models import Venue
from routes.helpers import login_required, success

venue_bp = Blueprint("venues", __name__)


def _venue_dict(venue):
    return {
        "id": venue.id, "name": venue.name, "sport": venue.sport,
        "city": venue.city, "address": venue.address,
        "latitude": venue.latitude, "longitude": venue.longitude,
        "price_per_hour": venue.price_per_hour, "rating": venue.rating,
    }


@venue_bp.get("/venues")
@login_required
def venues_list():
    query = Venue.query
    if request.args.get("city"):
        query = query.filter(Venue.city.ilike(f"%{request.args['city']}%"))
    if request.args.get("sport"):
        query = query.filter_by(sport=request.args["sport"])
    return render_template("venues.html", venues=query.all())


@venue_bp.get("/venues/<int:venue_id>")
@login_required
def venue_detail(venue_id):
    venue = Venue.query.get_or_404(venue_id)
    return render_template("venues.html", venues=[venue], venue=venue)


@venue_bp.get("/api/venues")
@login_required
def api_venues():
    query = Venue.query
    if request.args.get("city"):
        query = query.filter(Venue.city.ilike(f"%{request.args['city']}%"))
    if request.args.get("sport"):
        query = query.filter_by(sport=request.args["sport"])
    return success({"venues": [_venue_dict(v) for v in query.all()]})
