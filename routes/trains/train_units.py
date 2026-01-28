from flask import Blueprint, render_template
from psycopg.rows import class_row

from database import get_db
from models.manufacturer import Manufacturer
from models.operator import Operator
from models.train.train_family import TrainFamily
from models.train.train_unit import TrainUnit

train_units = Blueprint("train_units", __name__)


@train_units.get("/")
def list_units():
    with get_db() as conn:
        with conn.cursor(row_factory=class_row(TrainUnit)) as c:
            all_units = c.execute("SELECT * FROM train_unit").fetchall()
        with conn.cursor(row_factory=class_row(Operator)) as c:
            all_operators = c.execute("SELECT * FROM operator").fetchall()
            all_operators = {
                operator.operator_id: operator for operator in all_operators
            }
        with conn.cursor(row_factory=class_row(TrainFamily)) as c:
            all_families = c.execute("SELECT * FROM train_family").fetchall()
            all_families = {family.train_family_id: family for family in all_families}
    return render_template(
        "trains/units/list.html",
        train_units=all_units,
        operators=all_operators,
        families=all_families,
    )
