from flask import Blueprint, render_template, request

from . import data

bp = Blueprint("views", __name__)

NAV = [("views.dashboard", "01", "Dashboard"),
       ("views.forecasting", "02", "Forecasting"),
       ("views.anomalies", "03", "Anomaly Detection"),
       ("views.map_view", "04", "Map Visualization")]


@bp.app_context_processor
def inject_nav():
    return {"nav": NAV}


@bp.route("/")
def dashboard():
    exp = request.args.get("experiment", "")
    route = request.args.get("route", "")
    return render_template(
        "dashboard.html", summary=data.SUMMARY, experiments=data.EXPERIMENTS,
        routes=data.routes_list(), sel_exp=exp, sel_route=route,
        scitags=data.filter_scitags(exp, route)[:3])


@bp.route("/forecasting")
def forecasting():
    return render_template("forecasting.html", scitags=data.SCITAGS)


@bp.route("/anomalies")
def anomalies():
    return render_template("anomalies.html", events=data.detected_events(), history=data.HISTORY)


@bp.route("/map")
def map_view():
    return render_template("map.html", experiments=data.EXPERIMENTS,
                           sel_exp=request.args.get("experiment", ""))
