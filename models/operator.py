from __future__ import annotations

from dataclasses import dataclass
from typing import Self, Optional

import psycopg
import wtforms
from psycopg.rows import class_row
from wtforms import Form

from database import all_languages


@dataclass
class Operator:
    operator_id: int
    english_name: str
    native_name: str
    native_name_language_code: str

    @staticmethod
    def create(conn: psycopg.Connection, form: OperatorForm):
        conn.execute(
            """
            INSERT INTO operator (english_name, native_name, native_name_language_code) 
            VALUES (%(english_name)s, %(native_name)s, %(native_name_language_code)s)
        """,
            {
                "english_name": form.english_name.data,
                "native_name": form.native_name.data,
                "native_name_language_code": form.native_name_language_code.data,
            },
        )

    @staticmethod
    def update(conn: psycopg.Connection, form: OperatorForm):
        conn.execute(
            """
            UPDATE operator
            SET english_name = %(english_name)s
              , native_name = %(native_name)s
              , native_name_language_code = %(native_name_language_code)s
            WHERE operator_id = %(operator_id)s
        """,
            {
                "operator_id": form.operator_id.data,
                "english_name": form.english_name.data,
                "native_name": form.native_name.data,
                "native_name_language_code": form.native_name_language_code.data,
            },
        )

    @classmethod
    def get(cls, conn: psycopg.Connection, operator_id: int) -> Optional[Self]:
        with conn.cursor(row_factory=class_row(cls)) as c:
            return c.execute(
                """
                SELECT operator_id
                  , english_name
                  , native_name
                  , native_name_language_code
                FROM operator
                WHERE operator_id = %s
            """,
                (operator_id,),
            ).fetchone()


class OperatorForm(Form):
    operator_id = wtforms.HiddenField()
    english_name = wtforms.StringField(
        label="Name (English)",
        description="Operator name in English",
        validators=[wtforms.validators.DataRequired()],
        render_kw={"placeholder": "Station name", "autocomplete": "off"},
    )
    native_name = wtforms.StringField(
        label="Name (Native)",
        description="Operator name in native language",
        validators=[wtforms.validators.DataRequired()],
        render_kw={"placeholder": "Station name (native)", "autocomplete": "off"},
    )
    native_name_language_code = wtforms.SelectField(
        label="Native language",
        description="Language of the operator name",
        choices=[("", "Select a language")]
        + [(lang["code"], lang["name"]) for lang in all_languages()],
        validators=[wtforms.validators.DataRequired()],
        render_kw={"autocomplete": "off"},
    )
