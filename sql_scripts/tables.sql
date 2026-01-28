CREATE SCHEMA train_travel;

CREATE TABLE train_travel.language
(
    code text NOT NULL
        PRIMARY KEY,
    name text NOT NULL
);

CREATE TABLE train_travel.manufacturer
(
    manufacturer_id           integer GENERATED ALWAYS AS IDENTITY
        PRIMARY KEY,
    english_name              text UNIQUE NOT NULL,
    native_name               text        NOT NULL,
    native_name_language_code text        NOT NULL
        CONSTRAINT manufacturer_native_name_language_code_fk
            REFERENCES train_travel.language
);

CREATE TABLE train_travel.operator
(
    operator_id               integer GENERATED ALWAYS AS IDENTITY
        PRIMARY KEY,
    english_name              text UNIQUE NOT NULL,
    native_name               text        NOT NULL,
    native_name_language_code text        NOT NULL
        CONSTRAINT operator_native_name_language_code_fk
            REFERENCES train_travel.language
);

CREATE TABLE train_travel.line
(
    line_id                   integer GENERATED ALWAYS AS IDENTITY
        PRIMARY KEY,
    english_name              text UNIQUE NOT NULL,
    native_name               text        NOT NULL,
    native_name_language_code text        NOT NULL
        CONSTRAINT line_native_name_language_code_fk
            REFERENCES train_travel.language,
    operator_id               integer     NOT NULL
        CONSTRAINT line_operator_id_fk
            REFERENCES train_travel.operator,
    color                     text        NOT NULL,
    prefix                    text        NOT NULL,
    electrification           integer,
    track_gauge               smallint    NOT NULL,
    operating_speed           real        NOT NULL
);

COMMENT ON COLUMN train_travel.line.color IS 'hex code';

COMMENT ON COLUMN train_travel.line.prefix IS 'preferably not too long';

COMMENT ON COLUMN train_travel.line.electrification IS 'v';

COMMENT ON COLUMN train_travel.line.track_gauge IS 'mm';

COMMENT ON COLUMN train_travel.line.operating_speed IS 'm/s';

CREATE TABLE train_travel.station
(
    station_id                integer GENERATED ALWAYS AS IDENTITY
        PRIMARY KEY,
    english_name              text UNIQUE            NOT NULL,
    native_name               text                   NOT NULL,
    native_name_language_code text                   NOT NULL
        CONSTRAINT station_native_name_language_code_fk
            REFERENCES language,
    is_depot                  boolean                NOT NULL,
    location                  geography(Point, 4326) NOT NULL
);

CREATE INDEX station_location_key
    ON train_travel.station USING gist (location);

CREATE TABLE line_stop
(
    line_stop_id integer GENERATED ALWAYS AS IDENTITY
        PRIMARY KEY,
    line_id      integer NOT NULL
        CONSTRAINT line_stop_line_id_fk
            REFERENCES train_travel.line,
    station_id   integer NOT NULL
        CONSTRAINT line_stop_station_id_fk
            REFERENCES train_travel.station,
    ordinal      integer NOT NULL
        CONSTRAINT line_stop_positive_ordinal
            CHECK (ordinal >= 0),
    CONSTRAINT line_stop_unique_stop_position
        UNIQUE (line_id, station_id, ordinal)
);


CREATE TABLE train_travel.train_family
(
    train_family_id           integer GENERATED ALWAYS AS IDENTITY
        PRIMARY KEY,
    english_name              text UNIQUE NOT NULL,
    native_name               text        NOT NULL,
    native_name_language_code text        NOT NULL
        CONSTRAINT train_family_native_name_language_code_fk
            REFERENCES train_travel.language,
    manufacturer_id           integer     NOT NULL
        CONSTRAINT train_family_manufacturer_id_fk
            REFERENCES train_travel.manufacturer,
    top_speed                 integer     NOT NULL,
    top_acceleration          real        NOT NULL,
    top_deceleration          real        NOT NULL,
    electrification           integer,
    gauge                     integer     NOT NULL
);

COMMENT ON COLUMN train_travel.train_family.top_speed IS 'km/h';

COMMENT ON COLUMN train_travel.train_family.top_acceleration IS 'km/(h*s)';

COMMENT ON COLUMN train_travel.train_family.top_deceleration IS 'km/(h*s)';

COMMENT ON COLUMN train_travel.train_family.electrification IS 'v';

COMMENT ON COLUMN train_travel.train_family.gauge IS 'mm';

CREATE TABLE train_travel.train_family_car
(
    train_family_car_id integer GENERATED ALWAYS AS IDENTITY
        PRIMARY KEY,
    train_family_id     integer NOT NULL
        CONSTRAINT train_family_car_train_family_id_fk
            REFERENCES train_travel.train_family,
    position            integer NOT NULL,
    passenger_capacity  integer NOT NULL,
    toilet              boolean NOT NULL,
    luxury_car          boolean NOT NULL,
    pantograph          boolean NOT NULL,
    CONSTRAINT unique_position_per_train_family
        UNIQUE (train_family_id, position)
);

CREATE TABLE train_travel.train_unit
(
    train_unit_id   integer GENERATED ALWAYS AS IDENTITY
        PRIMARY KEY,
    msn             integer DEFAULT 0 NOT NULL,
    train_family_id integer           NOT NULL
        CONSTRAINT train_train_family_id_fk
            REFERENCES train_travel.train_family,
    operator_id     integer           NOT NULL
        CONSTRAINT train_operator_id_fk
            REFERENCES train_travel.operator
);

CREATE TABLE train_travel.timetable
(
    timetable_id     integer GENERATED ALWAYS AS IDENTITY
        PRIMARY KEY,
    line_id          integer NOT NULL
        CONSTRAINT timetable_line_id_fk
            REFERENCES train_travel.line,
    reporting_number text    NOT NULL,
    train_unit_id    integer NOT NULL
        CONSTRAINT timetable_train_unit_id_fk
            REFERENCES train_travel.train_unit
);

CREATE TABLE train_travel.timetable_entries
(
    entry_id     integer GENERATED ALWAYS AS IDENTITY
        PRIMARY KEY,
    timetable_id integer             NOT NULL
        CONSTRAINT timetable_entries_timetable_id_fk
            REFERENCES train_travel.timetable,
    station_id   integer             NOT NULL,
    departure    time with time zone NOT NULL
);

