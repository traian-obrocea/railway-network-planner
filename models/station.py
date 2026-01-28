from dataclasses import dataclass
from decimal import Decimal

import wtforms
from wtforms.form import Form

from database import all_languages


@dataclass
class Station:
    station_id: int
    english_name: str
    native_name: str
    native_name_language_code: str
    is_depot: bool
    latitude: Decimal
    longitude: Decimal


class StationForm(Form):
    station_id = wtforms.HiddenField()
    english_name = wtforms.StringField(
        label="Name (English)",
        description="Station name in English",
        validators=[wtforms.validators.DataRequired()],
        render_kw={"placeholder": "Station name", "autocomplete": "off"},
    )
    native_name = wtforms.StringField(
        label="Name (Native)",
        description="Station name in native language",
        validators=[wtforms.validators.DataRequired()],
        render_kw={"placeholder": "Station name (native)", "autocomplete": "off"},
    )
    native_name_language_code = wtforms.SelectField(
        label="Native language",
        description="Language of the station name",
        choices=[("", "Select a language")]
        + [(lang["code"], lang["name"]) for lang in all_languages()],
        validators=[wtforms.validators.DataRequired()],
        render_kw={"autocomplete": "off"},
    )
    is_depot = wtforms.BooleanField(
        label="Is depot?",
        description="Is this station a depot?",
        default=False,
        render_kw={"autocomplete": "off"},
    )
    latitude = wtforms.DecimalField(
        label="Latitude",
        id="lat",
        description="Station latitude",
        default=Decimal(51.50500),
        places=5,
        validators=[
            wtforms.validators.DataRequired(),
            wtforms.validators.NumberRange(min=-90, max=90),
        ],
        render_kw={"placeholder": "Latitude", "step": 0.00001, "autocomplete": "off"},
    )
    longitude = wtforms.DecimalField(
        label="Longitude",
        id="lon",
        description="Station longitude",
        default=Decimal(-0.09),
        places=5,
        validators=[
            wtforms.validators.DataRequired(),
            wtforms.validators.NumberRange(min=-180, max=180),
        ],
        render_kw={"placeholder": "Longitude", "step": 0.00001, "autocomplete": "off"},
    )
