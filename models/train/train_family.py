from dataclasses import dataclass
from typing import Optional

import wtforms
from wtforms.form import Form

from database import all_languages


@dataclass
class TrainFamilyCar:
    train_family_car_id: int
    train_family_id: int
    position: int
    passenger_capacity: int
    toilet: bool
    luxury_car: bool
    pantograph: bool


@dataclass
class TrainFamily:
    train_family_id: int
    english_name: str
    native_name: str
    native_name_language_code: str
    manufacturer_id: int
    top_speed: int
    top_acceleration: float
    top_deceleration: float
    electrification: Optional[int]
    gauge: int


class TrainFamilyCarForm(Form):
    train_family_car_id = wtforms.HiddenField()
    train_family_id = wtforms.HiddenField()
    position = wtforms.HiddenField()
    passenger_capacity = wtforms.IntegerField(
        label="Passenger capacity",
        description="Maximum number of passengers allowed on the car",
        validators=[wtforms.validators.DataRequired()],
        render_kw={"placeholder": "Passenger capacity", "autocomplete": "off"},
    )
    toilet = wtforms.BooleanField(
        label="Toilet", description="Car has a toilet", default=False
    )
    luxury_car = wtforms.BooleanField(
        label="Luxury car", description="Car is a luxury car", default=False
    )
    pantograph = wtforms.BooleanField(
        label="Pantograph", description="Car has a pantograph", default=False
    )


class TrainFamilyForm(Form):
    train_family_id = wtforms.HiddenField()
    english_name = wtforms.StringField(
        label="Name (English)",
        description="Train family name in English",
        validators=[wtforms.validators.DataRequired()],
        render_kw={"placeholder": "Train family name", "autocomplete": "off"},
    )
    native_name = wtforms.StringField(
        label="Name (Native)",
        description="Train family name in native language",
        validators=[wtforms.validators.DataRequired()],
        render_kw={"placeholder": "Train family name (native)", "autocomplete": "off"},
    )
    native_name_language_code = wtforms.SelectField(
        label="Native language",
        description="Language of the train family name",
        choices=[("", "Select a language")]
        + [(lang["code"], lang["name"]) for lang in all_languages()],
        validators=[wtforms.validators.DataRequired()],
        render_kw={"autocomplete": "off"},
    )
    manufacturer_id = wtforms.SelectField(
        label="Manufacturer",
        description="Manufacturer of the train family",
        choices=[("", "Select a manufacturer")],
        validators=[wtforms.validators.DataRequired()],
        render_kw={"autocomplete": "off"},
    )
    top_speed = wtforms.IntegerField(
        label="Top speed",
        description="Top speed of the train family",
        validators=[
            wtforms.validators.DataRequired(),
            wtforms.validators.NumberRange(min=1),
        ],
        render_kw={"placeholder": "Top speed", "autocomplete": "off", "unit": "km/h"},
    )
    top_acceleration = wtforms.FloatField(
        label="Top acceleration",
        description="Top acceleration of the train family",
        validators=[
            wtforms.validators.DataRequired(),
            wtforms.validators.NumberRange(min=0.01),
        ],
        render_kw={
            "placeholder": "Top acceleration",
            "autocomplete": "off",
            "unit": "km/(h*s)",
        },
    )
    top_deceleration = wtforms.FloatField(
        label="Top deceleration",
        description="Top deceleration of the train family",
        validators=[
            wtforms.validators.DataRequired(),
            wtforms.validators.NumberRange(min=0.01),
        ],
        render_kw={
            "placeholder": "Top deceleration",
            "autocomplete": "off",
            "unit": "&minus;km/(h*s)",
        },
    )
    electrification = wtforms.IntegerField(
        label="Electrification",
        description="Electrification of the train family",
        validators=[
            wtforms.validators.Optional(),
            wtforms.validators.NumberRange(min=1),
        ],
        render_kw={
            "placeholder": "Electrification",
            "autocomplete": "off",
            "unit": "V",
        },
    )
    gauge = wtforms.IntegerField(
        label="Gauge",
        description="Gauge of the train family",
        validators=[
            wtforms.validators.DataRequired(),
            wtforms.validators.NumberRange(min=1),
        ],
        render_kw={"placeholder": "Gauge", "autocomplete": "off", "unit": "mm"},
    )
    cars = wtforms.FieldList(
        wtforms.FormField(TrainFamilyCarForm),
        min_entries=1,
        label="Cars",
        description="Cars of the train family",
    )
