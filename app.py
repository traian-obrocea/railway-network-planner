import os

from dotenv import load_dotenv
from flask import Flask, render_template
from psycopg.rows import dict_row

from database import get_db
from routes.timetables import timetables
from routes.lines import lines
from routes.manufacturers import manufacturers
from routes.operators import operators
from routes.stations import stations
from routes.trains.trains import trains
from routes.routing import routing

app = Flask(__name__)

load_dotenv()

app.register_blueprint(stations, url_prefix="/stations")
app.register_blueprint(operators, url_prefix="/operators")
app.register_blueprint(manufacturers, url_prefix="/manufacturers")
app.register_blueprint(lines, url_prefix="/lines")
app.register_blueprint(trains, url_prefix="/trains")
app.register_blueprint(timetables, url_prefix="/timetables")
app.register_blueprint(routing, url_prefix="/routing")
app.secret_key = os.getenv("FLASK_SECRET_KEY")


@app.route("/")
@app.get("/home")
def index():
    return render_template("index.html")


@app.get("/set-demo-data")
def set_demo_data():
    with get_db() as conn:
        with open("sql_scripts/demo_data.sql", "r") as f:
            conn.execute(f.read())
            conn.commit()
    return "", 204


@app.get("/simulation_data")
def get_data():
    with get_db() as conn:
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute(
                "SELECT "
                "station_id, "
                "english_name AS name,"
                "ST_X(ST_Transform(location::geometry, 3857))/100 AS x,"
                "ST_Y(ST_Transform(location::geometry, 3857))/100 AS y"
                " FROM train_travel.station"
            )
            stations = {str(row["station_id"]): row for row in cur.fetchall()}

            cur.execute("""
                SELECT line_id, color FROM train_travel.line
            """)
            lines = {row["line_id"]: {**row, "stops": []} for row in cur.fetchall()}

            cur.execute(
                "SELECT line_id, station_id, ordinal FROM line_stop ORDER BY line_id, ordinal"
            )
            for row in cur.fetchall():
                lines[row["line_id"]]["stops"].append(row)

            cur.execute("""
                SELECT t.timetable_id, json_agg(te ORDER BY te.departure) AS entries
                FROM train_travel.timetable t
                JOIN train_travel.timetable_entries te ON t.timetable_id = te.timetable_id
                GROUP BY t.timetable_id
            """)
            timetables = cur.fetchall()

            return {"stations": stations, "lines": lines, "timetables": timetables}


@app.get("/simulation")
def simulation():
    return render_template("simulation/index.html")


if __name__ == "__main__":
    app.run(debug=True)
