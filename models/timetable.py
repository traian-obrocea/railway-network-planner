from dataclasses import dataclass
import datetime as dt

import wtforms
from wtforms.form import Form


@dataclass
class Timetable:
    timetable_id: int
    line_id: int
    reporting_number: str
    train_unit_id: int


@dataclass
class TimetableEntry:
    entry_id: int
    timetable_id: int
    station_id: int  # departing from
    departure: dt.time


class TimetableEntryForm(Form):
    entry_id = wtforms.HiddenField()
    station_id = wtforms.HiddenField()
    departure = wtforms.TimeField(
        label="Departing time",
        description="Departing time of the timetable entry",
        validators=[wtforms.validators.DataRequired()],
        render_kw={"autocomplete": "off"},
    )


class TimetableForm(Form):
    timetable_id = wtforms.HiddenField()
    line_id = wtforms.SelectField(
        label="Line",
        description="Line of the timetable",
        choices=[("", "Select a line")],
        validators=[wtforms.validators.DataRequired()],
        render_kw={"autocomplete": "off"},
    )
    reporting_number = wtforms.StringField(
        label="Reporting number",
        description="Reporting number of the timetable",
        validators=[wtforms.validators.DataRequired()],
        render_kw={"placeholder": "Reporting number", "autocomplete": "off"},
    )
    train_family_id = wtforms.SelectField(
        label="Train family",
        description="Train family of the timetable",
        choices=[("", "Select a train family")],
        validators=[wtforms.validators.DataRequired()],
        render_kw={"autocomplete": "off"},
    )
    entries = wtforms.FieldList(
        wtforms.FormField(TimetableEntryForm), min_entries=1, max_entries=100
    )
