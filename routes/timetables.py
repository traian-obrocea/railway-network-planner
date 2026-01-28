import datetime as dt
import logging

import psycopg
from flask import Blueprint, render_template, jsonify, request, flash, redirect, url_for
from psycopg.rows import class_row

from database import get_db
from models.line import Line
from models.station import Station
from models.timetable import Timetable, TimetableForm
from models.train.train_family import TrainFamily

timetables = Blueprint("timetables", __name__)
logger = logging.getLogger(__name__)


@timetables.get("/")
def list_timetables():
    with get_db() as conn:
        with conn.cursor(row_factory=class_row(Timetable)) as c:
            all_timetables = c.execute("SELECT * FROM timetable").fetchall()
        with conn.cursor(row_factory=class_row(Line)) as c:
            all_lines = c.execute("SELECT * FROM line_v").fetchall()
            all_lines = {line.line_id: line for line in all_lines}
    return render_template(
        "timetables/list.html", timetables=all_timetables, lines=all_lines
    )


@timetables.get("/stations_for_line/<int:line_id>")
def stations_for_line(line_id: int):
    with get_db() as conn:
        query = """
            SELECT sv.*
            FROM station_v sv
            JOIN line_stop ls ON sv.station_id = ls.station_id AND ls.line_id = %s
            ORDER BY ls.ordinal;
        """
        with conn.cursor(row_factory=class_row(Station)) as c:
            all_stations = c.execute(query, (line_id,)).fetchall()
    return jsonify(all_stations)


@timetables.get("/travel_time_for_stations/<int:line_id>/<int:train_family_id>")
def travel_time_for_stations(line_id: int, train_family_id: int):
    with get_db() as conn:
        with conn.cursor(row_factory=class_row(TrainFamily)) as c:
            tf_info: TrainFamily | None = c.execute(
                "SELECT * FROM train_family WHERE train_family_id = %s",
                (train_family_id,),
            ).fetchone()
    if tf_info is None:
        return "Train family not found", 404
    query = """
    WITH station_ids(id_list) AS (SELECT stops
                              FROM line_v
                              WHERE line_id = %s),
         indexed_ids AS (SELECT id, ord
                         FROM station_ids,
                              UNNEST(id_list) WITH ORDINALITY AS t(id, ord)),
         paired_ids AS (SELECT a.id  AS id1,
                               b.id  AS id2,
                               a.ord AS ord1,
                               b.ord AS ord2
                        FROM indexed_ids a
                                 JOIN indexed_ids b ON b.ord = a.ord + 1),
         distances AS (SELECT p.id1,
                              s1.english_name                       AS s1name,
                              p.id2,
                              s2.english_name                       AS s2name,
                              p.ord1,
                              st_distance(s1.location, s2.location) AS distance_meters
                       FROM paired_ids p
                                JOIN station s1 ON s1.station_id = p.id1
                                JOIN station s2 ON s2.station_id = p.id2)
    SELECT calculate_travel_time(distance_meters,
                                 %s / 3.6,
                                 %s / 3.6,
                                 %s / 3.6)
    FROM distances
    ORDER BY ord1;
    """
    with get_db() as conn:
        result = conn.execute(
            query,
            (
                line_id,
                tf_info.top_acceleration,
                -tf_info.top_deceleration,
                tf_info.top_speed,
            ),
        ).fetchall()
    result = [r["calculate_travel_time"] for r in result]
    return result


@timetables.get("/new")
def new_timetable():
    form = TimetableForm()
    del form.timetable_id

    form.entries.append_entry()

    with get_db() as conn:
        with conn.cursor(row_factory=class_row(Line)) as c:
            all_lines = c.execute(
                "SELECT * FROM line_v ORDER BY english_name"
            ).fetchall()
        with conn.cursor(row_factory=class_row(TrainFamily)) as c:
            all_families = c.execute("SELECT * FROM train_family").fetchall()

    form.line_id.choices += [(line.line_id, line.english_name) for line in all_lines]
    form.train_family_id.choices += [
        (family.train_family_id, family.english_name) for family in all_families
    ]
    return render_template("timetables/new.html", form=form)


@timetables.post("/new")
def create_timetable():
    form = TimetableForm(request.form)
    entries = []
    date = dt.date(2025, 1, 1)
    i = 0
    while True:
        key_1 = f"departure-time-{i}"
        key_2 = f"entry-{i}"
        if key_1 not in request.form or key_2 not in request.form:
            break
        time = request.form[key_1].split(":")
        time = dt.datetime.combine(
            date, dt.time(int(time[0]), int(time[1])), tzinfo=dt.timezone.utc
        )
        entries.append((time, request.form[key_2]))
        i += 1
    for entry_p, entry_f in zip(entries, entries[1:]):
        if entry_p[0] > entry_f[0]:
            return "Invalid timetable", 400

    try:
        with get_db() as conn:
            tt_id = conn.execute(
                "INSERT INTO timetable (line_id, reporting_number, train_unit_id)"
                " VALUES (%s, %s, %s) RETURNING timetable_id",
                (
                    form.line_id.data,
                    form.reporting_number.data,
                    form.train_family_id.data,
                ),
            ).fetchone()
            for entry in entries:
                conn.execute(
                    "INSERT INTO timetable_entries (timetable_id, station_id, departure) VALUES (%s, %s, %s)",
                    (tt_id["timetable_id"], entry[1], entry[0]),
                )
            conn.commit()
        flash("Timetable added", "success")
        return redirect(url_for("timetables.list_timetables"))
    except psycopg.Error:
        logger.exception("Error creating timetable")
        return "Unable to create timetable", 400


@timetables.get("/<int:timetable_id>")
def get_timetable(timetable_id: int):
    pass


@timetables.delete("/<int:timetable_id>")
def delete_timetable(timetable_id: int):
    try:
        with get_db() as conn:
            conn.execute(
                "DELETE FROM timetable_entries WHERE timetable_id = %s", (timetable_id,)
            )
            conn.execute(
                "DELETE FROM timetable WHERE timetable_id = %s", (timetable_id,)
            )
            conn.commit()
    except psycopg.Error:
        logger.exception("Error deleting timetable")
        return "Unable to delete timetable", 500
    return "", 200
