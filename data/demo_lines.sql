INSERT INTO train_travel.line_v (english_name, native_name, native_name_language_code, operator_id, color, prefix, electrification, track_gauge, operating_speed, stops) VALUES
('Karasuma', '烏丸', 'ja', 
(SELECT operator_id FROM train_travel.operator WHERE english_name = 'Kyōto Municipal Transportation Bureau'), '#3cb371', 'K', 1500, 500, 150, (SELECT array_agg(st.station_id order by v.ordinal) AS stops FROM (VALUES 
('Kokusaikaikan', 0),('Matsugasaki', 1),('Kitayama', 2),('Kitaōji', 3),('Kuramaguchi', 4),('Imadegawa', 5),('Marutamachi', 6),('Karasuma Oike', 7),('Shijō', 8),('Gojō', 9),('Kyōto', 10),('Kujō', 11),('Jujō', 12),('Kuinabashi', 13),('Takeda', 14)
) AS v(value, ordinal) JOIN train_travel.station AS st ON v.value = st.english_name)),
('Yamanote', '山手', 'ja', 
(SELECT operator_id FROM train_travel.operator WHERE english_name = 'JR East'), '#9acd32', 'JY', 1500, 500, 150, (SELECT array_agg(st.station_id order by v.ordinal) AS stops FROM (VALUES 
('Shinagawa', 0),('Ōsaki', 1),('Gotanda', 2),('Meguro', 3),('Ebisu', 4),('Shibuya', 5),('Harajuku', 6),('Yoyogi', 7),('Shinjuku', 8),('Shin-Ōkubo', 9),('Takadanobaba', 10),('Mejiro', 11),('Ikebukuro', 12),('Ōtsuka', 13),('Sugamo', 14),('Komagome', 15),('Tabata', 16),('Nishi-Nippori', 17),('Nippori', 18),('Uguisudani', 19),('Ueno', 20),('Okachimachi', 21),('Akihabara', 22),('Kanda', 23),('Tōkyō', 24),('Yūrakuchō', 25),('Shimbashi', 26),('Hamamatsuchō', 27),('Tamachi', 28),('Takanawa Gateway', 29)
) AS v(value, ordinal) JOIN train_travel.station AS st ON v.value = st.english_name)),
('Nara', '奈良', 'ja', 
(SELECT operator_id FROM train_travel.operator WHERE english_name = 'JR West'), '#b67c2b', 'D', 1500, 500, 150, (SELECT array_agg(st.station_id order by v.ordinal) AS stops FROM (VALUES 
('Kyōto', 0),('Tōfukuji', 1),('Inari', 2),('JR Fujinomori', 3),('Momoyama', 4),('Rokujizō', 5),('Kohata', 6),('Ōbaku', 7),('Uji', 8),('JR Ogura', 9),('Shinden', 10),('Jōyō', 11),('Nagaike', 12),('Yamashiro-Aodani', 13),('Yamashiro-Taga', 14),('Tamamizu', 15),('Tanakura', 16),('Kamikoma', 17),('Kizu', 18),('Narayama', 19),('Nara', 20)
) AS v(value, ordinal) JOIN train_travel.station AS st ON v.value = st.english_name)),
('Tokaido Shinkansen', '東海道新幹線', 'ja', 
(SELECT operator_id FROM train_travel.operator WHERE english_name = 'JR Central'), '#1153af', 'T', 1500, 500, 150, (SELECT array_agg(st.station_id order by v.ordinal) AS stops FROM (VALUES 
('Tōkyō', 0),('Shinagawa', 1),('Shin-Yokohama', 2),('Odawara', 3),('Atami', 4),('Mishima', 5),('Shin-Fuji', 6),('Shizuoka', 7),('Kakegawa', 8),('Hamamatsu', 9),('Toyohashi', 10),('Mikawa-Anjō', 11),('Nagoya', 12),('Gifu-Hashima', 13),('Maibara', 14),('Kyōto', 15),('Shin-Ōsaka', 16)
) AS v(value, ordinal) JOIN train_travel.station AS st ON v.value = st.english_name)),
('Keiō', '京王', 'ja', 
(SELECT operator_id FROM train_travel.operator WHERE english_name = 'Keiō Corporation'), '#dd0077', 'KO', 1500, 500, 150, (SELECT array_agg(st.station_id order by v.ordinal) AS stops FROM (VALUES 
('Shinjuku', 0),('Sasazuka', 1),('Daitabashi', 2),('Meidaimae', 3),('Shimo-takaido', 4),('Sakurajōsui', 5),('Kami-Kitazawa', 6),('Hachimanyama', 7),('Roka-kōen', 8),('Chitose-karasuyama', 9),('Sengawa', 10),('Tsutsujigaoka', 11),('Shibasaki', 12),('Kokuryō', 13),('Fuda', 14),('Chōfu', 15),('Nishi-chōfu', 16),('Tobitakyū', 17),('Musashinodai', 18),('Tama-reien', 19),('Higashi-fuchū', 20),('Fuchū', 21),('Bubaigawara', 22),('Nakagawara', 23),('Seiseki-sakuragaoka', 24),('Mogusaen', 25),('Takahatafudō', 26),('Minamidaira', 27),('Hirayamajōshi-kōen', 28),('Naganuma', 29),('Kitano', 30),('Keiō-hachiōji', 31)
) AS v(value, ordinal) JOIN train_travel.station AS st ON v.value = st.english_name)),
('Marunouchi', '東京メトロ丸ノ内線', 'ja', 
(SELECT operator_id FROM train_travel.operator WHERE english_name = 'Tokyo Metro'), '#f62e36', 'M', 1500, 500, 150, (SELECT array_agg(st.station_id order by v.ordinal) AS stops FROM (VALUES 
('Ogikubo', 0),('Minami-asagaya', 1),('Shin-koenji', 2),('Higashi-koenji', 3),('Shin-nakano', 4),('Nakano-sakaue', 5),('Nishi-shinjuku', 6),('Shinjuku', 7),('Shinjuku-sanchōme', 8),('Shinjuku-gyoemmae', 9),('Yotsuya-sanchōme', 10),('Yotsuya', 11),('Akasaka-mitsuke', 12),('Kokkai-gijidō-mae', 13),('Kasumigaseki', 14),('Ginza', 15),('Tōkyō', 16),('Ōtemachi', 17),('Awajichō', 18),('Ochanomizu', 19),('Hongō-sanchōme', 20),('Kōrakuen', 21),('Myōgadani', 22),('Shin-ōtsuka', 23),('Ikebukuro', 24)
) AS v(value, ordinal) JOIN train_travel.station AS st ON v.value = st.english_name));