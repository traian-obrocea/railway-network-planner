import logging

import psycopg
from flask import Blueprint, render_template, request, flash, redirect, url_for
from psycopg.rows import class_row

from database import get_db
from models.line import Line, LineForm
from models.operator import Operator
from models.station import Station

lines = Blueprint("lines", __name__)
logger = logging.getLogger(__name__)


@lines.get("/")
def list_lines():
    with get_db() as conn:
        with conn.cursor(row_factory=class_row(Line)) as c:
            all_lines = c.execute(
                "SELECT * FROM line_v ORDER BY english_name"
            ).fetchall()
        with conn.cursor(row_factory=class_row(Operator)) as c:
            all_operators = c.execute("SELECT * FROM operator").fetchall()
            all_operators = {op.operator_id: op for op in all_operators}
        with conn.cursor(row_factory=class_row(Station)) as c:
            all_stations = c.execute("SELECT * FROM station_v").fetchall()
            all_stations = {station.station_id: station for station in all_stations}
    return render_template(
        "lines/list.html",
        lines=all_lines,
        operators=all_operators,
        stations=all_stations,
    )


@lines.get("/new")
def new_line_page():
    form = LineForm()
    with get_db() as conn:
        with conn.cursor(row_factory=class_row(Operator)) as c:
            all_operators = c.execute("SELECT * FROM operator").fetchall()
        with conn.cursor(row_factory=class_row(Station)) as c:
            all_stations = c.execute("SELECT * FROM station_v").fetchall()

    form.initalize(all_operators, all_stations)
    form.process()
    return render_template("lines/new.html", form=form, stations=all_stations)


@lines.post("/new")
def new_line():
    form = LineForm(request.form)
    with get_db() as conn:
        with conn.cursor(row_factory=class_row(Operator)) as c:
            all_operators = c.execute("SELECT * FROM operator").fetchall()
        with conn.cursor(row_factory=class_row(Station)) as c:
            all_stations = c.execute("SELECT * FROM station_v").fetchall()
    form.initalize(all_operators, all_stations)

    if not form.validate():
        return render_template("lines/new.html", form=form, stations=all_stations)

    try:
        with get_db() as conn:
            conn.execute(
                """
                INSERT INTO line_v (english_name, native_name, native_name_language_code, operator_id, color, prefix, electrification, track_gauge, operating_speed, stops)
                VALUES (%(english_name)s, 
                        %(native_name)s, 
                        %(native_name_language_code)s, 
                        %(operator_id)s, 
                        %(color)s, 
                        %(prefix)s, 
                        %(electrification)s, 
                        %(track_gauge)s, 
                        %(operating_speed)s, 
                        %(stops)s)
            """,
                {
                    "english_name": form.english_name.data,
                    "native_name": form.native_name.data,
                    "native_name_language_code": form.native_name_language_code.data,
                    "operator_id": form.operator_id.data,
                    "color": form.color.data,
                    "prefix": form.prefix.data,
                    "electrification": form.electrification.data,
                    "track_gauge": form.track_gauge.data,
                    "operating_speed": form.operating_speed.data,
                    "stops": form.stops.data,
                },
            )
            conn.commit()
    except psycopg.Error:
        logger.exception("Error adding line")
        flash("Unable to add line", "error")
        return render_template("lines/new.html", form=form, stations=all_stations)

    flash("Line added", "success")
    return redirect(url_for("lines.list_lines"))


@lines.get("/<int:line_id>")
def edit_line_page(line_id: int):
    with get_db(class_row(Line)) as conn:
        line = conn.execute(
            "SELECT * FROM line_v WHERE line_id = %(line_id)s", {"line_id": line_id}
        ).fetchone()
    form = LineForm(obj=line)
    with get_db() as conn:
        with conn.cursor(row_factory=class_row(Operator)) as c:
            all_operators = c.execute("SELECT * FROM operator").fetchall()
        with conn.cursor(row_factory=class_row(Station)) as c:
            all_stations = c.execute("SELECT * FROM station_v").fetchall()
    form.initalize(all_operators, all_stations)
    return render_template("lines/edit.html", form=form, stations=all_stations)


@lines.post("/<int:line_id>")
def edit_line(line_id: int):
    form = LineForm(request.form)
    with get_db() as conn:
        with conn.cursor(row_factory=class_row(Operator)) as c:
            all_operators = c.execute("SELECT * FROM operator").fetchall()
        with conn.cursor(row_factory=class_row(Station)) as c:
            all_stations = c.execute("SELECT * FROM station_v").fetchall()
    form.initalize(all_operators, all_stations)

    if not form.validate():
        return render_template("lines/edit.html", form=form, stations=all_stations)

    try:
        with get_db() as conn:
            conn.execute(
                """
                UPDATE line_v
                SET english_name = %(english_name)s
                , native_name = %(native_name)s
                , native_name_language_code = %(native_name_language_code)s
                , operator_id = %(operator_id)s
                , color = %(color)s
                , prefix = %(prefix)s
                , electrification = %(electrification)s
                , track_gauge = %(track_gauge)s
                , operating_speed = %(operating_speed)s
                , stops = %(stops)s
                WHERE line_id = %(line_id)s
            """,
                {
                    "english_name": form.english_name.data,
                    "native_name": form.native_name.data,
                    "native_name_language_code": form.native_name_language_code.data,
                    "operator_id": form.operator_id.data,
                    "color": form.color.data,
                    "prefix": form.prefix.data,
                    "electrification": form.electrification.data,
                    "track_gauge": form.track_gauge.data,
                    "operating_speed": form.operating_speed.data,
                    "stops": form.stops.data,
                    "line_id": line_id,
                },
            )
            conn.commit()
    except psycopg.Error:
        logger.exception("Error editing line")
        flash("Unable to edit line", "error")
        return render_template("lines/edit.html", form=form, stations=all_stations)

    flash("Line edited", "success")
    return redirect(url_for("lines.list_lines"))


@lines.delete("/<int:line_id>")
def delete_line(line_id: int):
    try:
        with get_db() as conn:
            conn.execute(
                "DELETE FROM line_v WHERE line_id = %(line_id)s", {"line_id": line_id}
            )
            conn.commit()
    except psycopg.Error:
        logger.exception("Error deleting line")
        return "Unable to delete line", 400
    return "", 200
