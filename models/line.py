from dataclasses import dataclass
from typing import Optional

import wtforms
from wtforms.form import Form

from database import all_languages
from models.operator import Operator
from models.station import Station


@dataclass
class Line:
    line_id: int
    english_name: str
    native_name: str
    native_name_language_code: str
    operator_id: int
    color: str
    prefix: str
    electrification: Optional[int]
    track_gauge: int
    operating_speed: float
    stops: list[int]


class LineForm(Form):
    line_id = wtforms.HiddenField()
    english_name = wtforms.StringField(
        label="Name (English)",
        description="Line name in English",
        validators=[wtforms.validators.DataRequired()],
        render_kw={"placeholder": "Line name", "autocomplete": "off"},
    )
    native_name = wtforms.StringField(
        label="Name (Native)",
        description="Line name in native language",
        validators=[wtforms.validators.DataRequired()],
        render_kw={"placeholder": "Line name (native)", "autocomplete": "off"},
    )
    native_name_language_code = wtforms.SelectField(
        label="Native language",
        description="Language of the line name",
        choices=[("", "Select a language")]
        + [(lang["code"], lang["name"]) for lang in all_languages()],
        validators=[wtforms.validators.DataRequired()],
        render_kw={"autocomplete": "off"},
    )
    operator_id = wtforms.SelectField(
        label="Operator",
        description="Operator of the line",
        choices=[("", "Select an operator")],
        validators=[wtforms.validators.DataRequired()],
        render_kw={"autocomplete": "off"},
    )
    color = wtforms.ColorField(
        label="Color",
        description="Line color",
        validators=[wtforms.validators.DataRequired()],
        default="#00FF00",
        render_kw={"autocomplete": "off"},
    )
    prefix = wtforms.StringField(
        label="Prefix",
        description="Line prefix",
        validators=[
            wtforms.validators.DataRequired(),
            wtforms.validators.Length(max=3),
        ],
        render_kw={"autocomplete": "off", "maxlength": 3},
    )
    electrification = wtforms.IntegerField(
        label="Electrification (V)",
        default=1500,
        description="Electrification of the line (leave blank if the line is not electrified)",
        validators=[
            wtforms.validators.Optional(),
            wtforms.validators.NumberRange(min=1),
        ],
        render_kw={"autocomplete": "off", "step": 1},
    )
    track_gauge = wtforms.IntegerField(
        label="Track gauge (mm)",
        description="Track gauge of the line",
        default=1435,
        validators=[
            wtforms.validators.DataRequired(),
            wtforms.validators.NumberRange(min=1),
        ],
        render_kw={"autocomplete": "off", "step": 1},
    )
    operating_speed = wtforms.FloatField(
        label="Operating speed (km/h)",
        description="Operating speed of the line",
        default=80.0,
        validators=[
            wtforms.validators.DataRequired(),
            wtforms.validators.NumberRange(min=1),
        ],
        render_kw={"autocomplete": "off", "step": 0.5},
    )
    stops = wtforms.SelectMultipleField(
        label="Stops",
        description="Stations along the line",
        choices=[],
        validators=[
            wtforms.validators.DataRequired(),
            wtforms.validators.Length(
                min=2, message="The line must have at least 2 stops."
            ),
        ],
        render_kw={"autocomplete": "off"},
    )

    def initalize(self, operators: list[Operator], stations: list[Station]):
        self.operator_id.choices += [
            (op.operator_id, op.english_name) for op in operators
        ]
        self.stops.choices = [
            (station.station_id, station.english_name) for station in stations
        ]
