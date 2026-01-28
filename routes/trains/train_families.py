import logging

import psycopg
from flask import Blueprint, render_template, flash, request
from psycopg.rows import class_row

from database import get_db
from models.manufacturer import Manufacturer
from models.train.train_family import TrainFamily, TrainFamilyForm

train_families = Blueprint("train_families", __name__)
logger = logging.getLogger(__name__)


@train_families.get("/")
def list_families():
    with get_db() as conn:
        with conn.cursor(row_factory=class_row(TrainFamily)) as c:
            all_families = c.execute("SELECT * FROM train_family").fetchall()
        with conn.cursor(row_factory=class_row(Manufacturer)) as c:
            all_manufacturers = c.execute("SELECT * FROM manufacturer").fetchall()
            all_manufacturers = {
                manufacturer.manufacturer_id: manufacturer
                for manufacturer in all_manufacturers
            }
    return render_template(
        "trains/families/list.html",
        train_families=all_families,
        manufacturers=all_manufacturers,
    )


@train_families.get("/new")
def new_family_page():
    form = TrainFamilyForm()
    del form.train_family_id
    with get_db() as conn:
        with conn.cursor(row_factory=class_row(Manufacturer)) as c:
            all_manufacturers = c.execute("SELECT * FROM manufacturer").fetchall()
    form.cars.append_entry()
    form.manufacturer_id.choices += [
        (manufacturer.manufacturer_id, manufacturer.english_name)
        for manufacturer in all_manufacturers
    ]
    return render_template("trains/families/new.html", form=form)


@train_families.post("/new")
def create_family():
    form = TrainFamilyForm(request.form)
    del form.train_family_id
    with get_db() as conn:
        with conn.cursor(row_factory=class_row(Manufacturer)) as c:
            all_manufacturers = c.execute("SELECT * FROM manufacturer").fetchall()
    form.manufacturer_id.choices += [
        (manufacturer.manufacturer_id, manufacturer.english_name)
        for manufacturer in all_manufacturers
    ]
    if not form.validate():
        return render_template("trains/families/new.html", form=form)

    try:
        with get_db() as conn:
            tf_id = conn.execute(
                """
                INSERT INTO train_family (english_name, native_name, native_name_language_code, manufacturer_id, top_speed, top_acceleration, top_deceleration, electrification, gauge)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                RETURNING train_family_id
            """,
                (
                    form.english_name.data,
                    form.native_name.data,
                    form.native_name_language_code.data,
                    form.manufacturer_id.data,
                    form.top_speed.data,
                    form.top_acceleration.data,
                    form.top_deceleration.data,
                    form.electrification.data,
                    form.gauge.data,
                ),
            ).fetchone()["train_family_id"]
    except psycopg.Error:
        logger.exception("Error adding train family")
        flash("Unable to add train family", "error")
        return render_template("trains/families/new.html", form=form)

    with get_db() as conn:
        for car in form.cars:
            conn.execute(
                """
                INSERT INTO train_family_car (train_family_id, position, passenger_capacity, toilet, luxury_car, pantograph)
                VALUES (%s, %s, %s, %s, %s, %s)
            """,
                (
                    tf_id,
                    car.position.data,
                    car.passenger_capacity.data,
                    car.toilet.data,
                    car.luxury_car.data,
                    car.pantograph.data,
                ),
            )
        conn.commit()
    flash("Train family added", "success")
    return render_template("trains/families/new.html", form=form)


@train_families.delete("/<int:train_family_id>")
def delete_family(train_family_id):
    with get_db() as conn:
        with conn.cursor() as c:
            c.execute(
                "DELETE FROM train_family_car WHERE train_family_id = %s",
                (train_family_id,),
            )
            c.execute(
                "DELETE FROM train_family WHERE train_family_id = %s",
                (train_family_id,),
            )
    return "", 204
