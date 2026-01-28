from dataclasses import dataclass

import wtforms
from wtforms.form import Form


@dataclass
class TrainUnit:
    train_unit_id: int
    train_family_id: int
    operator_id: int
    msn: int


class TrainUnitForm(Form):
    train_unit_id = wtforms.HiddenField()
    train_family_id = wtforms.SelectField(
        label="Train family",
        description="Train family of the train unit",
        choices=[("", "Select a train family")],
        validators=[wtforms.validators.DataRequired()],
        render_kw={"autocomplete": "off"},
    )
    operator_id = wtforms.SelectField(
        label="Operator",
        description="Operator of the train unit",
        choices=[("", "Select an operator")],
        validators=[wtforms.validators.DataRequired()],
        render_kw={"autocomplete": "off"},
    )
    msn = wtforms.IntegerField(
        label="MSN",
        description="MSN of the train unit",
        validators=[wtforms.validators.DataRequired()],
        render_kw={"autocomplete": "off"},
    )
