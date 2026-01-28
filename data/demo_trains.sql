
INSERT INTO train_travel.train_family (english_name, native_name, native_name_language_code, manufacturer_id, top_speed, top_acceleration, top_deceleration, electrification, gauge) 
VALUES (
    'Kyoto Municipal Subway 20 Series', 
    '京都市交通局20系電車', 
    'ja', 
    (SELECT manufacturer_id FROM train_travel.manufacturer WHERE english_name = 'Kinki Sharyo'), 
    '105',
    '3.3', 
    '3.5', 
    '1500', 
    '1435'
);
DO $$
    DECLARE
        tf_id int;
    BEGIN
        tf_id := (SELECT train_family_id FROM train_travel.train_family WHERE english_name = 'Kyoto Municipal Subway 20 Series');
        FOR i IN 1..6 LOOP
            INSERT INTO train_travel.train_family_car (train_family_id, position, passenger_capacity, toilet, luxury_car, pantograph) 
            VALUES (tf_id, i, 143, 
                false,
                false,
                CASE WHEN i IN (1, 3) THEN true ELSE false END
            );
        END LOOP;



INSERT INTO train_travel.train_unit (train_family_id, msn, operator_id) VALUES

(tf_id, 1, (SELECT operator_id FROM train_travel.operator WHERE english_name = 'Kyōto Municipal Transportation Bureau')), 
(tf_id, 2, (SELECT operator_id FROM train_travel.operator WHERE english_name = 'Kyōto Municipal Transportation Bureau')), 
(tf_id, 3, (SELECT operator_id FROM train_travel.operator WHERE english_name = 'Kyōto Municipal Transportation Bureau')), 
(tf_id, 4, (SELECT operator_id FROM train_travel.operator WHERE english_name = 'Kyōto Municipal Transportation Bureau')), 
(tf_id, 5, (SELECT operator_id FROM train_travel.operator WHERE english_name = 'Kyōto Municipal Transportation Bureau')), 
(tf_id, 6, (SELECT operator_id FROM train_travel.operator WHERE english_name = 'Kyōto Municipal Transportation Bureau'));

    END
$$;


INSERT INTO train_travel.train_family (english_name, native_name, native_name_language_code, manufacturer_id, top_speed, top_acceleration, top_deceleration, electrification, gauge) 
VALUES (
    '205-0 Series', 
    '205系0番台', 
    'ja', 
    (SELECT manufacturer_id FROM train_travel.manufacturer WHERE english_name = 'Hitachi'), 
    '100',
    '1.7', 
    '3.6', 
    '1500', 
    '1067'
);
DO $$
    DECLARE
        tf_id int;
    BEGIN
        tf_id := (SELECT train_family_id FROM train_travel.train_family WHERE english_name = '205-0 Series');
        FOR i IN 1..4 LOOP
            INSERT INTO train_travel.train_family_car (train_family_id, position, passenger_capacity, toilet, luxury_car, pantograph) 
            VALUES (tf_id, i, 144, 
                false,
                false,
                CASE WHEN i IN (1, 4) THEN true ELSE false END
            );
        END LOOP;



INSERT INTO train_travel.train_unit (train_family_id, msn, operator_id) VALUES

(tf_id, 1, (SELECT operator_id FROM train_travel.operator WHERE english_name = 'JR West')), 
(tf_id, 2, (SELECT operator_id FROM train_travel.operator WHERE english_name = 'JR West')), 
(tf_id, 3, (SELECT operator_id FROM train_travel.operator WHERE english_name = 'JR West')), 
(tf_id, 4, (SELECT operator_id FROM train_travel.operator WHERE english_name = 'JR West')), 
(tf_id, 5, (SELECT operator_id FROM train_travel.operator WHERE english_name = 'JR West')), 
(tf_id, 6, (SELECT operator_id FROM train_travel.operator WHERE english_name = 'JR West'));

    END
$$;


INSERT INTO train_travel.train_family (english_name, native_name, native_name_language_code, manufacturer_id, top_speed, top_acceleration, top_deceleration, electrification, gauge) 
VALUES (
    'E235-0', 
    'E235系0番台', 
    'ja', 
    (SELECT manufacturer_id FROM train_travel.manufacturer WHERE english_name = 'Japan Transport Engineering Company'), 
    '120',
    '3.0', 
    '4.2', 
    '1500', 
    '1067'
);
DO $$
    DECLARE
        tf_id int;
    BEGIN
        tf_id := (SELECT train_family_id FROM train_travel.train_family WHERE english_name = 'E235-0');
        FOR i IN 1..11 LOOP
            INSERT INTO train_travel.train_family_car (train_family_id, position, passenger_capacity, toilet, luxury_car, pantograph) 
            VALUES (tf_id, i, 160, 
                CASE WHEN i IN (1, 5, 6) THEN true ELSE false END,
                CASE WHEN i IN (4, 5) THEN true ELSE false END,
                CASE WHEN i IN (3, 7, 10) THEN true ELSE false END
            );
        END LOOP;



INSERT INTO train_travel.train_unit (train_family_id, msn, operator_id) VALUES

(tf_id, 1, (SELECT operator_id FROM train_travel.operator WHERE english_name = 'JR East')), 
(tf_id, 2, (SELECT operator_id FROM train_travel.operator WHERE english_name = 'JR East')), 
(tf_id, 3, (SELECT operator_id FROM train_travel.operator WHERE english_name = 'JR East')), 
(tf_id, 4, (SELECT operator_id FROM train_travel.operator WHERE english_name = 'JR East')), 
(tf_id, 5, (SELECT operator_id FROM train_travel.operator WHERE english_name = 'JR East')), 
(tf_id, 6, (SELECT operator_id FROM train_travel.operator WHERE english_name = 'JR East'));

    END
$$;


INSERT INTO train_travel.train_family (english_name, native_name, native_name_language_code, manufacturer_id, top_speed, top_acceleration, top_deceleration, electrification, gauge) 
VALUES (
    'N700S Series', 
    'N700S系', 
    'ja', 
    (SELECT manufacturer_id FROM train_travel.manufacturer WHERE english_name = 'Hitachi'), 
    '285',
    '2.6', 
    '3.6', 
    '25000', 
    '1435'
);
DO $$
    DECLARE
        tf_id int;
    BEGIN
        tf_id := (SELECT train_family_id FROM train_travel.train_family WHERE english_name = 'N700S Series');
        FOR i IN 1..16 LOOP
            INSERT INTO train_travel.train_family_car (train_family_id, position, passenger_capacity, toilet, luxury_car, pantograph) 
            VALUES (tf_id, i, 83, 
                CASE WHEN i IN (1, 3, 5, 7, 9, 11, 13, 15) THEN true ELSE false END,
                CASE WHEN i IN (8, 9, 10) THEN true ELSE false END,
                CASE WHEN i IN (5, 12) THEN true ELSE false END
            );
        END LOOP;



INSERT INTO train_travel.train_unit (train_family_id, msn, operator_id) VALUES

(tf_id, 1, (SELECT operator_id FROM train_travel.operator WHERE english_name = 'JR Central')), 
(tf_id, 2, (SELECT operator_id FROM train_travel.operator WHERE english_name = 'JR Central')), 
(tf_id, 3, (SELECT operator_id FROM train_travel.operator WHERE english_name = 'JR Central')), 
(tf_id, 4, (SELECT operator_id FROM train_travel.operator WHERE english_name = 'JR Central')), 
(tf_id, 5, (SELECT operator_id FROM train_travel.operator WHERE english_name = 'JR Central')), 
(tf_id, 6, (SELECT operator_id FROM train_travel.operator WHERE english_name = 'JR Central')), 
(tf_id, 7, (SELECT operator_id FROM train_travel.operator WHERE english_name = 'JR Central')), 
(tf_id, 8, (SELECT operator_id FROM train_travel.operator WHERE english_name = 'JR Central')), 
(tf_id, 9, (SELECT operator_id FROM train_travel.operator WHERE english_name = 'JR Central')), 
(tf_id, 10, (SELECT operator_id FROM train_travel.operator WHERE english_name = 'JR Central'));

    END
$$;


INSERT INTO train_travel.train_family (english_name, native_name, native_name_language_code, manufacturer_id, top_speed, top_acceleration, top_deceleration, electrification, gauge) 
VALUES (
    'Keiō 9000 Series', 
    '京王9000系', 
    'ja', 
    (SELECT manufacturer_id FROM train_travel.manufacturer WHERE english_name = 'Nippon Sharyo'), 
    '110',
    '3.3', 
    '4.5', 
    '1500', 
    '1372'
);
DO $$
    DECLARE
        tf_id int;
    BEGIN
        tf_id := (SELECT train_family_id FROM train_travel.train_family WHERE english_name = 'Keiō 9000 Series');
        FOR i IN 1..8 LOOP
            INSERT INTO train_travel.train_family_car (train_family_id, position, passenger_capacity, toilet, luxury_car, pantograph) 
            VALUES (tf_id, i, 152, 
                false,
                false,
                CASE WHEN i IN (3, 6, 7) THEN true ELSE false END
            );
        END LOOP;



INSERT INTO train_travel.train_unit (train_family_id, msn, operator_id) VALUES

(tf_id, 1, (SELECT operator_id FROM train_travel.operator WHERE english_name = 'Keiō Corporation')), 
(tf_id, 2, (SELECT operator_id FROM train_travel.operator WHERE english_name = 'Keiō Corporation')), 
(tf_id, 3, (SELECT operator_id FROM train_travel.operator WHERE english_name = 'Keiō Corporation')), 
(tf_id, 4, (SELECT operator_id FROM train_travel.operator WHERE english_name = 'Keiō Corporation')), 
(tf_id, 5, (SELECT operator_id FROM train_travel.operator WHERE english_name = 'Keiō Corporation')), 
(tf_id, 6, (SELECT operator_id FROM train_travel.operator WHERE english_name = 'Keiō Corporation'));

    END
$$;
