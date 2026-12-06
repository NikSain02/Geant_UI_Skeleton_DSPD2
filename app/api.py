"""JSON endpoints used by the page scripts. Also reusable by other clients."""
from flask import Blueprint, jsonify, request

from . import data

bp = Blueprint("api", __name__)


@bp.route("/traffic")
def traffic():
    return jsonify(data.traffic(request.args.get("experiment", ""), request.args.get("route", "")))


@bp.route("/forecast/<int:tag>")
def forecast(tag):
    result = data.forecast(tag)
    return (jsonify(result), 200) if result else (jsonify(error="Unknown SciTag"), 404)


@bp.route("/anomalies/<event_id>")
def anomaly(event_id):
    result = data.anomaly(event_id)
    return (jsonify(result), 200) if result else (jsonify(error="Unknown event"), 404)


@bp.route("/map")
def map_routes():
    return jsonify(data.map_data(request.args.get("experiment", "")))
