from flask import Flask, jsonify
from flask_cors import CORS
from services.analysis import *

app = Flask(__name__)
CORS(app)  # allow frontend to connect

app.json.sort_keys = False

#overview kpi's
@app.route("/api/total-accidents")
def total_accidents_route():
    return jsonify(total_accidents())

@app.route("/api/total-fatalities")
def total_fatalities_route():
    return jsonify(total_fatalities())

@app.route("/api/injury-rate")
def injury_rate():
    return jsonify(total_injury_rate())

@app.route("/api/daily-accidents")
def daily_accidents():
    return jsonify(avg_daily_accidents())

# overview charts
@app.route("/api/year")
def year():
    return jsonify(accidents_by_year())

@app.route("/api/fatalities")
def fatalities():
    return jsonify(fatalities_by_year())


# time analysis kpis

@app.route("/api/peak-hour")
def peak_hour_route():
    return jsonify(peak_hour())

@app.route("/api/most-dangerous-day")
def dangerous_day():
    return jsonify(most_dangerous_day())

@app.route("/api/most-dangerous-month")
def dangerous_month():
    return jsonify(most_dangerous_month())

@app.route("/api/rush-hour-share")
def rush_hour_share():
    return jsonify(compute_rush_hour_share())

@app.route("/api/time-summary")
def time_summary_route():
    return jsonify(time_summary())

# time analysis Charts

@app.route("/api/hourly")
def hour():
    return jsonify(accidents_by_hour())

@app.route("/api/daily")
def day():
    return jsonify(accidents_by_day())

@app.route("/api/monthly")
def month():
    return jsonify(accidents_by_month())

@app.route("/api/accidents-monthly")
def accidents_monthly():
    return jsonify(accidents_by_month_year())

@app.route("/api/hourly-by-day-type")
def hourly_by_day_type_route():
    return jsonify(hourly_by_day_type())

@app.route("/api/rush-vs-non-rush")
def rush_vs_non_rush_route():
    return jsonify(rush_vs_non_rush())


#sverity kpis 

@app.route("/api/total-injury-collisions")
def total_injury_collisions_route():
    return jsonify(total_injury_collisions())

if __name__ == "__main__":
    app.run(debug=True)