import json
import textwrap
from jinja2 import Template

with open("stations.json", "r") as f:
    stations = json.load(f)

with open("lines.json", "r") as f:
    lines = json.load(f)

with open("operators.json", "r") as f:
    operators = json.load(f)

with open("manufacturers.json", "r") as f:
    manufacturers = json.load(f)

with open("trains.json", "r") as f:
    trains = json.load(f)

with open("timetables.json", "r") as f:
    timetables = json.load(f)


def gen_stations():
    header = "INSERT INTO train_travel.station (english_name, native_name, native_name_language_code, is_depot, location)  VALUES"
    snippets = []
    for station in stations:
        snippets.append(
            f"('{station['name_english']}', '{station['name_native']}', 'ja', {station['is_depot']}, st_geogfromtext('SRID=4326;POINT({station['longitude']} {station['latitude']})')),"
        )
    snippets[-1] = snippets[-1][:-1] + ";"
    return "\n".join([header] + snippets)


def gen_lines():
    header = "INSERT INTO train_travel.line_v (english_name, native_name, native_name_language_code, operator_id, color, prefix, electrification, track_gauge, operating_speed, stops) VALUES"
    snippets = []
    for line in lines:
        data = f"('{line['name_english']}', '{line['name_native']}', 'ja', \n"
        data += f"(SELECT operator_id FROM train_travel.operator WHERE english_name = '{line['operator']}'), "
        data += f"'#{str(hex(line['color'])[2:])}', "
        data += f"'{line['prefix']}', 1500, 500, 150, "
        array_agg = "SELECT array_agg(st.station_id order by v.ordinal) AS stops FROM (VALUES \n"
        for idx, stop in enumerate(line["stations"]):
            array_agg += f"('{stop}', {idx}),"
        array_agg = array_agg[:-1]
        array_agg += "\n) AS v(value, ordinal) JOIN train_travel.station AS st ON v.value = st.english_name"
        data += "(" + array_agg + ")),"
        snippets.append(data)
    snippets[-1] = snippets[-1][:-1] + ";"
    return "\n".join([header] + snippets)


def gen_operators():
    header = "INSERT INTO train_travel.operator (english_name, native_name, native_name_language_code) VALUES"
    snippets = []
    for operator in operators:
        snippets.append(
            f"('{operator['name_english']}', '{operator['name_native']}', 'ja'),"
        )
    snippets[-1] = snippets[-1][:-1] + ";"
    return "\n".join([header] + snippets)


def gen_manufacturers():
    header = "INSERT INTO train_travel.manufacturer (english_name, native_name, native_name_language_code) VALUES"
    snippets = []
    for manufacturer in manufacturers:
        snippets.append(
            f"('{manufacturer['name_english']}', '{manufacturer['name_native']}', '{manufacturer['native_language_code']}'),"
        )
    snippets[-1] = snippets[-1][:-1] + ";"
    return "\n".join([header] + snippets)


def make_entry(train):
    add_trains_template = Template(
        """
        ====
        INSERT INTO train_travel.train_unit (train_family_id, msn, operator_id) VALUES
        {% for train in trains %}
        (tf_id, {{train.msn}}, (SELECT operator_id FROM train_travel.operator WHERE english_name = '{{train.operator}}')){% if not loop.last %}, {% else %};{% endif %}{% endfor %}
    """.replace("====", "")
    )
    code = textwrap.dedent(f"""
        INSERT INTO train_travel.train_family (english_name, native_name, native_name_language_code, manufacturer_id, top_speed, top_acceleration, top_deceleration, electrification, gauge) 
        VALUES (
            '%(name_english)s', 
            '%(name_native)s', 
            '%(native_language_code)s', 
            (SELECT manufacturer_id FROM train_travel.manufacturer WHERE english_name = '%(manufacturer)s'), 
            '%(top_speed)s',
            '%(max_accel)s', 
            '%(max_decel)s', 
            '%(electrification)s', 
            '%(track_gauge)s'
        );
        DO $$
            DECLARE
                tf_id int;
            BEGIN
                tf_id := (SELECT train_family_id FROM train_travel.train_family WHERE english_name = '%(name_english)s');
                FOR i IN 1..%(car_count)d LOOP
                    INSERT INTO train_travel.train_family_car (train_family_id, position, passenger_capacity, toilet, luxury_car, pantograph) 
                    VALUES (tf_id, i, %(pax_capacity)d, 
                        {f"CASE WHEN i IN {str(tuple(train['toilet']))} THEN true ELSE false END" if len(train["toilet"]) > 0 else "false"},
                        {f"CASE WHEN i IN {str(tuple(train['luxury_car']))} THEN true ELSE false END" if len(train["luxury_car"]) > 0 else "false"},
                        {f"CASE WHEN i IN {str(tuple(train['pantographs']))} THEN true ELSE false END" if len(train["pantographs"]) > 0 else "false"}
                    );
                END LOOP;
                
                {add_trains_template.render(trains=train["trains"])}
            END
        $$;
        """)
    return code % train


def gen_trains():
    data = []
    for train_family in trains:
        data.append(make_entry(train_family))
    return "\n".join(data)


def make_timetable(timetable):
    code = Template("""
        DO $$
        DECLARE tt_id int;
        BEGIN
        INSERT INTO timetable (line_id, reporting_number, train_unit_id) VALUES
        (
            (SELECT line_id FROM train_travel.line WHERE english_name = '{{ timetable['line'] }}'),
            '{{ timetable['reporting_number'] }}',
            (
                SELECT train_unit_id FROM train_unit tu 
                JOIN train_family tf 
                ON tu.train_family_id = tf.train_family_id 
                WHERE tf.english_name = '{{ timetable['train_family'] }}' AND tu.msn = {{ timetable['unit'] }}
            )
        ) RETURNING timetable_id INTO tt_id;
        
        INSERT INTO timetable_entries (timetable_id, station_id, departure) VALUES
        {% for entry in timetable['entries'] %}
        (
            tt_id, 
            (SELECT station_id FROM train_travel.station WHERE english_name = '{{ entry['departing_station'] }}'), 
        '{{ entry['departure'] }}'::time){% if loop.last %};{% else %},{% endif %}
        {% endfor %}
        
        END
        $$;
    """)

    return code.render(timetable=timetable)


def gen_timetables():
    data = []
    for timetable in timetables:
        data.append(make_timetable(timetable))
    return "\n".join(data)


with open("demo_stations.sql", "w") as f:
    f.write(gen_stations())

with open("demo_lines.sql", "w") as f:
    f.write(gen_lines())

with open("demo_operators.sql", "w") as f:
    f.write(gen_operators())

with open("demo_manufacturers.sql", "w") as f:
    f.write(gen_manufacturers())

with open("demo_trains.sql", "w") as f:
    f.write(gen_trains())

with open("demo_timetables.sql", "w") as f:
    f.write(gen_timetables())
