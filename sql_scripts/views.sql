-- Station view

CREATE VIEW train_travel.station_v AS
SELECT station_id,
       english_name,
       native_name,
       native_name_language_code,
       is_depot,
       st_x(st_transform(location::geometry, 4326)) AS longitude,
       st_y(st_transform(location::geometry, 4326)) AS latitude
FROM train_travel.station;

CREATE FUNCTION train_travel.manage_station_v()
    RETURNS trigger AS
$$
BEGIN
    IF tg_op = 'INSERT' THEN
        INSERT INTO train_travel.station (english_name, native_name, native_name_language_code, is_depot, location)
        VALUES (new.english_name, new.native_name, new.native_name_language_code, new.is_depot,
                st_transform(st_setsrid(st_makepoint(new.longitude, new.latitude), 3857), 4326));
        RETURN new;
    ELSIF tg_op = 'UPDATE' THEN
        UPDATE train_travel.station
        SET english_name              = new.english_name,
            native_name               = new.native_name,
            native_name_language_code = new.native_name_language_code,
            is_depot                  = new.is_depot,
            location                  = st_transform(st_setsrid(st_makepoint(new.longitude, new.latitude), 3857), 4326)
        WHERE station_id = new.station_id;
        RETURN new;
    END IF;
END ;
$$
    LANGUAGE plpgsql;

CREATE TRIGGER manage_station_v_trigger
    INSTEAD OF INSERT OR UPDATE
    ON train_travel.station_v
    FOR EACH ROW
EXECUTE PROCEDURE train_travel.manage_station_v();

-- Line view

CREATE VIEW train_travel.line_v AS
WITH stops_array AS (SELECT ls.line_id, ARRAY_AGG(ls.station_id ORDER BY ls.ordinal) AS stops
                     FROM train_travel.line_stop ls
                     GROUP BY ls.line_id)
SELECT l.line_id,
       l.english_name,
       l.native_name,
       l.native_name_language_code,
       l.operator_id,
       l.color,
       l.prefix,
       l.electrification,
       l.track_gauge,
       ROUND((l.operating_speed * 3.6)::numeric, 3)::real AS operating_speed, -- i'm not sure if this is the preferred way to do this
       sa.stops
FROM train_travel.line l
         JOIN stops_array sa ON l.line_id = sa.line_id;

COMMENT ON COLUMN train_travel.line_v.operating_speed IS 'km/h';

CREATE FUNCTION train_travel.manage_line_v()
    RETURNS trigger AS
$$
DECLARE
    created_line_id integer;
BEGIN
    IF tg_op = 'INSERT' THEN
        -- create line
        INSERT INTO train_travel.line (english_name, native_name, native_name_language_code, operator_id, color, prefix,
                                       electrification, track_gauge, operating_speed)
        VALUES (new.english_name, new.native_name, new.native_name_language_code, new.operator_id, new.color,
                new.prefix, new.electrification, new.track_gauge, new.operating_speed / 3.6)
        RETURNING line_id INTO created_line_id;
        -- create line stops
        FOR i IN 1 .. ARRAY_UPPER(new.stops, 1)
            LOOP
                INSERT INTO train_travel.line_stop (line_id, station_id, ordinal)
                VALUES (created_line_id, new.stops[i], i);
            END LOOP;
        RETURN new;
    ELSIF tg_op = 'UPDATE' THEN
        -- update line properties
        UPDATE train_travel.line
        SET english_name              = new.english_name,
            native_name               = new.native_name,
            native_name_language_code = new.native_name_language_code,
            operator_id               = new.operator_id,
            color                     = new.color,
            prefix                    = new.prefix,
            electrification           = new.electrification,
            track_gauge               = new.track_gauge,
            operating_speed           = new.operating_speed / 3.6
        WHERE line_id = new.line_id;

        -- delete old stops
        DELETE FROM train_travel.line_stop WHERE line_id = new.line_id;

        -- create new stops
        FOR i IN 1 .. ARRAY_UPPER(new.stops, 1)
            LOOP
                INSERT INTO train_travel.line_stop (line_id, station_id, ordinal)
                VALUES (new.line_id, new.stops[i], i);
            END LOOP;
        RETURN new;
    ELSIF tg_op = 'DELETE' THEN
        DELETE FROM train_travel.line_stop WHERE line_id = old.line_id;
        DELETE FROM train_travel.line WHERE line_id = old.line_id;
        RETURN old;
    END IF;
END
$$ LANGUAGE plpgsql;

CREATE TRIGGER manage_line_v_trigger
    INSTEAD OF INSERT OR UPDATE OR DELETE
    ON train_travel.line_v
    FOR EACH ROW
EXECUTE PROCEDURE train_travel.manage_line_v();
