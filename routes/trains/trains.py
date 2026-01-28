from flask import Blueprint, render_template

from routes.trains.train_families import train_families
from routes.trains.train_units import train_units

trains = Blueprint("trains", __name__)
trains.register_blueprint(train_families, url_prefix="/families")
trains.register_blueprint(train_units, url_prefix="/units")


@trains.get("/")
def index():
    return render_template("trains/index.html")
