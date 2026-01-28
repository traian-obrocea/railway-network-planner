import logging

import psycopg
from flask import Blueprint, render_template, flash, redirect, url_for, request
from psycopg.rows import class_row

from database import get_db
from models.manufacturer import Manufacturer, ManufacturerForm

manufacturers = Blueprint("manufacturers", __name__)
logger = logging.getLogger(__name__)


@manufacturers.get("/")
def list_manufacturers():
    with get_db() as conn:
        with conn.cursor(row_factory=class_row(Manufacturer)) as c:
            all_manufacturers = c.execute("""
                SELECT manufacturer_id, english_name, native_name, native_name_language_code FROM manufacturer
            """).fetchall()
    return render_template("manufacturers/list.html", manufacturers=all_manufacturers)


@manufacturers.get("/new")
def new_manufacturer_page():
    form = ManufacturerForm()
    return render_template("manufacturers/new.html", form=form)


@manufacturers.post("/new")
def new_manufacturer():
    form = ManufacturerForm(request.form)
    if not form.validate():
        return render_template("manufacturers/new.html", form=form)

    try:
        with get_db() as conn:
            Manufacturer.create(conn, form)
            conn.commit()
    except psycopg.Error:
        logger.exception("Error adding manufacturer")
        flash("Unable to add manufacturer", "error")
        return render_template("manufacturers/new.html", form=form)

    flash("Manufacturer added", "success")
    return redirect(url_for("manufacturers.list_manufacturers"))


@manufacturers.get("/<int:manufacturer_id>")
def edit_manufacturer_page(manufacturer_id: int):
    with get_db() as conn:
        op = Manufacturer.get(conn, manufacturer_id)
    form = ManufacturerForm(obj=op)
    return render_template(
        "manufacturers/edit.html", form=form, manufacturer_id=manufacturer_id
    )


@manufacturers.post("/<int:manufacturer_id>")
def edit_manufacturer(manufacturer_id: int):
    form = ManufacturerForm(request.form)
    if not form.validate():
        return render_template(
            "manufacturers/edit.html", form=form, manufacturer_id=manufacturer_id
        )

    try:
        with get_db() as conn:
            Manufacturer.update(conn, form)
            conn.commit()
    except psycopg.Error:
        logger.exception("Error editing manufacturer")
        flash("Unable to edit manufacturer", "error")
        return render_template(
            "manufacturers/edit.html", form=form, manufacturer_id=manufacturer_id
        )

    flash("Manufacturer edited", "success")
    return redirect(url_for("manufacturers.list_manufacturers"))


@manufacturers.delete("/<int:manufacturer_id>")
def delete_manufacturer(manufacturer_id: int):
    try:
        with get_db() as conn:
            conn.execute(
                "DELETE FROM manufacturer WHERE manufacturer_id = %s",
                (manufacturer_id,),
            )
            conn.commit()
    except psycopg.Error:
        logger.exception("Error deleting manufacturer")
        return "Unable to delete manufacturer", 400
    return "", 200
