import time

import wtforms
from flask import Blueprint, render_template, request
from psycopg.rows import class_row
from wtforms.form import Form

from database import get_db
from mcraptor import McRAPTOR
import datetime as dt

from models.line import Line
from models.station import Station
from models.timetable import Timetable, TimetableEntry

routing = Blueprint("routing", __name__)


class RoutingInputForm(Form):
    source = wtforms.SelectField(
        label="Source station",
        description="Source station",
        choices=[("", "Select a station")],
        validators=[wtforms.validators.DataRequired()],
        render_kw={"autocomplete": "off"},
    )
    departure_time = wtforms.TimeField(
        label="Departure time",
        description="Departure time",
        validators=[wtforms.validators.DataRequired()],
        render_kw={"autocomplete": "off"},
    )
    dest = wtforms.SelectField(
        label="Destination station",
        description="Destination station",
        choices=[("", "Select a station")],
        validators=[wtforms.validators.DataRequired()],
        render_kw={"autocomplete": "off"},
    )


@routing.get("/")
def index():
    form = RoutingInputForm()
    with get_db() as conn:
        conn.row_factory = class_row(Station)
        stations = conn.execute("SELECT * FROM station_v").fetchall()
    form.source.choices = form.dest.choices = [
        (str(s.station_id), s.english_name) for s in stations
    ]
    return render_template("routing/index.html", form=form)


def tuple_to_in(en):
    elems = list(en)
    return f"{tuple(elems)}" if len(elems) > 1 else f"({elems[0]})"


@routing.post("/query/mcraptor")
def query():
    form = RoutingInputForm(request.form)
    with get_db() as conn:
        conn.row_factory = class_row(Station)
        stations = conn.execute("SELECT * FROM station_v").fetchall()
    form.source.choices = form.dest.choices = [
        (str(s.station_id), s.english_name) for s in stations
    ]
    if not form.validate():
        return render_template("routing/fragments/error.html", form=form)

    source_station_id = int(form.source.data)
    departure_time = form.departure_time.data
    d = dt.date(2025, 1, 1)
    departure_time = dt.datetime.combine(d, departure_time, tzinfo=dt.timezone.utc)
    destination_station_id = int(form.dest.data)
    mcraptor = McRAPTOR.load()
    start = time.time()
    journeys = mcraptor.run(
        source_station_id,
        destination_station_id,
        departure_time - mcraptor.MINIMUM_CONNECTION_TIME,
    )
    end = time.time()
    print(f"RAPTOR search took {(end - start) * 1000:.3f} ms")
    if not journeys:
        return render_template(
            "routing/fragments/result.html",
            path=[],
            lines={},
            stations={},
            timetables={},
        )

    journey_paths: dict = {}
    reqd_stations = set()
    reqd_lines = set()
    reqd_timetables = set()
    total_time = 0
    for journey in journeys:
        start = time.time()
        path = mcraptor.reconstruct_journey(journey)
        end = time.time()
        total_time += end - start
        journey_paths[journey] = path
        for step in path:
            reqd_stations.add(step["from_stop_id"])
            reqd_stations.add(step["to_stop_id"])
            reqd_lines.add(step["route_id"])
            reqd_timetables.add(step["trip_id"])
    print(f"Reconstruction of all found paths took {total_time * 1000:.3f} ms")

    with get_db() as conn:
        with conn.cursor(row_factory=class_row(Station)) as cursor:
            stations = cursor.execute(
                f"SELECT * FROM station_v WHERE station_id IN {tuple_to_in(tuple(reqd_stations))}"
            ).fetchall()
            stations = {station.station_id: station for station in stations}
        with conn.cursor(row_factory=class_row(Timetable)) as cursor:
            timetables = cursor.execute(
                f"SELECT * FROM timetable WHERE timetable_id IN {tuple_to_in(tuple(reqd_timetables))}"
            ).fetchall()
            timetables = {timetable.timetable_id: timetable for timetable in timetables}
        with conn.cursor(row_factory=class_row(TimetableEntry)) as cursor:
            timetable_entries = cursor.execute(
                f"SELECT * FROM timetable_entries WHERE timetable_id IN {tuple_to_in(tuple(reqd_timetables))}"
            ).fetchall()
            timetable_entries = {
                (te.timetable_id, te.station_id): te for te in timetable_entries
            }
        with conn.cursor(row_factory=class_row(Line)) as cursor:
            lines = cursor.execute(
                f"SELECT * FROM line_v WHERE line_id IN {tuple_to_in(tuple(reqd_lines))}"
            ).fetchall()
            lines = {line.line_id: line for line in lines}
    return render_template(
        "routing/fragments/result.html",
        journeys=journeys,
        stations=stations,
        timetable_entries=timetable_entries,
        timetables=timetables,
        lines=lines,
        journey_paths=journey_paths,
    )
