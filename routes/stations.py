import logging
import os

import psycopg.errors
from flask import Blueprint, render_template, request, redirect, url_for, flash
from psycopg.rows import class_row

from database import get_db
from models.station import Station, StationForm

stations = Blueprint("stations", __name__)
logger = logging.getLogger(__name__)


@stations.get("/")
def list_stations():
    with get_db() as conn:
        with conn.cursor(row_factory=class_row(Station)) as c:
            all_stations = c.execute("""
                SELECT station_id, english_name, native_name, native_name_language_code, is_depot, longitude, latitude FROM station_v
            """).fetchall()
    return render_template("stations/list.html", stations=all_stations)


@stations.get("/new")
def new_station_page():
    form = StationForm()
    return render_template(
        "stations/new.html",
        form=form,
        map_provider_access_token=os.getenv("MAP_PROVIDER_ACCESS_TOKEN"),
    )


@stations.post("/new")
def new_station():
    form = StationForm(request.form)
    if not form.validate():
        return render_template(
            "stations/new.html",
            form=form,
            map_provider_access_token=os.getenv("MAP_PROVIDER_ACCESS_TOKEN"),
        )

    try:
        with get_db() as conn:
            conn.execute(
                """
                INSERT INTO station_v (english_name, native_name, native_name_language_code, is_depot, longitude, latitude)
                VALUES (%(english_name)s, %(native_name)s, %(native_name_language_code)s, %(is_depot)s, %(longitude)s, %(latitude)s) 
            """,
                {
                    "english_name": form.english_name.data,
                    "native_name": form.native_name.data,
                    "native_name_language_code": form.native_name_language_code.data,
                    "is_depot": form.is_depot.data,
                    "latitude": form.latitude.data,
                    "longitude": form.longitude.data,
                },
            )
            conn.commit()
    except psycopg.Error:
        logger.exception("Error adding station")
        flash("Unable to add station", "error")
        return render_template(
            "stations/new.html",
            form=form,
            map_provider_access_token=os.getenv("MAP_PROVIDER_ACCESS_TOKEN"),
        )

    flash("Station added", "success")
    return redirect(url_for("stations.list_stations"))


@stations.get("/<int:station_id>")
def edit_station_page(station_id):
    with get_db(class_row(Station)) as conn:
        station = conn.execute(
            """SELECT station_id
                                       , english_name
                                       , native_name
                                       , native_name_language_code
                                       , is_depot
                                       , longitude
                                       , latitude FROM station_v WHERE station_id = %s""",
            (station_id,),
        ).fetchone()
    form = StationForm(obj=station)
    return render_template(
        "stations/edit.html",
        form=form,
        map_provider_access_token=os.getenv("MAP_PROVIDER_ACCESS_TOKEN"),
    )


@stations.post("/<int:station_id>")
def edit_station(station_id):
    form = StationForm(request.form)
    if not form.validate():
        return render_template(
            "stations/edit.html",
            form=form,
            map_provider_access_token=os.getenv("MAP_PROVIDER_ACCESS_TOKEN"),
        )

    try:
        with get_db() as conn:
            conn.execute(
                """
                UPDATE station_v
                SET english_name = %(english_name)s
                , native_name = %(native_name)s
                , native_name_language_code = %(native_name_language_code)s
                , is_depot = %(is_depot)s
                , longitude = %(longitude)s
                , latitude = %(latitude)s
                WHERE station_id = %(station_id)s
            """,
                {
                    "station_id": station_id,
                    "english_name": form.english_name.data,
                    "native_name": form.native_name.data,
                    "native_name_language_code": form.native_name_language_code.data,
                    "is_depot": form.is_depot.data,
                    "latitude": form.latitude.data,
                    "longitude": form.longitude.data,
                },
            )
    except psycopg.Error:
        logger.exception("Error editing station")
        flash("Unable to edit station", "error")
        return render_template(
            "stations/edit.html",
            form=form,
            map_provider_access_token=os.getenv("MAP_PROVIDER_ACCESS_TOKEN"),
        )

    flash("Edited station", "success")
    return redirect(url_for("stations.list_stations"))


@stations.delete("/<int:station_id>")
def delete_station(station_id: int):
    try:
        with get_db() as conn:
            conn.execute("DELETE FROM station_v WHERE station_id = %s", (station_id,))
            conn.commit()
    except psycopg.Error:
        logger.exception("Error deleting station")
        return "Unable to delete station", 400
    return "", 200
