import logging

import psycopg
from flask import Blueprint, render_template, flash, redirect, url_for, request
from psycopg.rows import class_row

from database import get_db
from models.operator import Operator, OperatorForm

operators = Blueprint("operators", __name__)
logger = logging.getLogger(__name__)


@operators.get("/")
def list_operators():
    with get_db() as conn:
        with conn.cursor(row_factory=class_row(Operator)) as c:
            all_operators = c.execute("""
                SELECT operator_id, english_name, native_name, native_name_language_code FROM operator
            """).fetchall()
    return render_template("operators/list.html", operators=all_operators)


@operators.get("/new")
def new_operator_page():
    form = OperatorForm()
    return render_template("operators/new.html", form=form)


@operators.post("/new")
def new_operator():
    form = OperatorForm(request.form)
    if not form.validate():
        return render_template("operators/new.html", form=form)

    try:
        with get_db() as conn:
            Operator.create(conn, form)
            conn.commit()
    except psycopg.Error:
        logger.exception("Error adding operator")
        flash("Unable to add operator", "error")
        return render_template("operators/new.html", form=form)

    flash("Operator added", "success")
    return redirect(url_for("operators.list_operators"))


@operators.get("/<int:operator_id>")
def edit_operator_page(operator_id: int):
    with get_db() as conn:
        op = Operator.get(conn, operator_id)
    form = OperatorForm(obj=op)
    return render_template("operators/edit.html", form=form, operator_id=operator_id)


@operators.post("/<int:operator_id>")
def edit_operator(operator_id: int):
    form = OperatorForm(request.form)
    if not form.validate():
        return render_template(
            "operators/edit.html", form=form, operator_id=operator_id
        )

    try:
        with get_db() as conn:
            Operator.update(conn, form)
            conn.commit()
    except psycopg.Error:
        logger.exception("Error editing operator")
        flash("Unable to edit operator", "error")
        return render_template(
            "operators/edit.html", form=form, operator_id=operator_id
        )

    flash("Operator edited", "success")
    return redirect(url_for("operators.list_operators"))


@operators.delete("/<int:operator_id>")
def delete_operator(operator_id: int):
    try:
        with get_db() as conn:
            conn.execute("DELETE FROM operator WHERE operator_id = %s", (operator_id,))
            conn.commit()
    except psycopg.Error:
        logger.exception("Error deleting operator")
        return "Unable to delete operator", 400
    return "", 200
