import json
import math
import psycopg
import datetime as dt

# --- Database Connection and Data Loading ---
# (This part remains unchanged)
conn = psycopg.connect(
    "host=localhost port=5432 dbname=postgres user=postgres password=postgres"
)

with open("trains.json", "r") as f:
    trains = json.load(f)

with open("lines.json", "r") as f:
    lines = json.load(f)

lines_to_trains = {
    lines[0]["name_english"]: trains[1],
    lines[1]["name_english"]: trains[2],
    lines[2]["name_english"]: trains[0],
    lines[3]["name_english"]: trains[3],
    lines[4]["name_english"]: trains[4],
    lines[5]["name_english"]: trains[1],
}

line_frequency = {
    lines[0]["name_english"]: 5,
    lines[1]["name_english"]: 7,
    lines[2]["name_english"]: 10,
    lines[3]["name_english"]: 6,
    lines[4]["name_english"]: 9,
    lines[5]["name_english"]: 5,
}

# --- Timetable Generation ---
timetables = []
back_and_forth = 5
hour_offset = 6
minute_offset = 0

for line in lines:
    train = lines_to_trains[line["name_english"]]
    unit_count = len(train["trains"])
    prefix = line["prefix"]

    # FIX: Use a dictionary to track the next departure time for each individual unit.
    unit_next_departure = {}
    initial_start_time = dt.datetime(2025, 1, 1, hour_offset, minute_offset, 0)

    # Stagger the initial departure for each unit on the line.
    for i in range(unit_count):
        unit_id = i + 1
        stagger_offset = dt.timedelta(
            minutes=(3 + line_frequency[line["name_english"]] * i)
        )
        unit_next_departure[unit_id] = initial_start_time + stagger_offset

    for run in range(back_and_forth):
        try:
            for unit in range(1, unit_count + 1):
                # FIX: Get the start time from the specific unit's next available slot.
                start_time = unit_next_departure[unit]

                # --- Outbound Trip ---
                timetable = {
                    "line": line["name_english"],
                    "reporting_number": f"{prefix}-{unit:03d}",
                    "train_family": train["name_english"],
                    "unit": unit,
                    "entries": [],
                }

                # Construct the database query (unchanged from original).
                query = f"""
                WITH station_ids(id_list) AS (SELECT stops
                                          FROM line_v
                                          WHERE english_name = '{line["name_english"]}'),
                 indexed_ids AS (SELECT id, ord
                                 FROM station_ids,
                                      UNNEST(id_list) WITH ORDINALITY AS t(id, ord)),
                 paired_ids AS (SELECT a.id  AS id1,
                                       b.id  AS id2,
                                       a.ord AS ord1,
                                       b.ord AS ord2
                                FROM indexed_ids a
                                         JOIN indexed_ids b ON b.ord = a.ord + 1),
                 distances AS (SELECT p.id1,
                                      s1.english_name                       AS s1name,
                                      p.id2,
                                      s2.english_name                       AS s2name,
                                      p.ord1,
                                      st_distance(s1.location, s2.location) AS distance_meters
                               FROM paired_ids p
                                        JOIN station s1 ON s1.station_id = p.id1
                                        JOIN station s2 ON s2.station_id = p.id2)
                SELECT id1,
                       s1name,
                       id2,
                       s2name,
                       distance_meters,
                       calculate_travel_time(distance_meters,
                                             {train["max_accel"]} / 3.6,
                                             -{math.floor(train["max_decel"] * 0.9 * 10) / 10} / 3.6,
                                             {train["top_speed"]} / 3.6)
                FROM distances
                ORDER BY ord1;
                """

                with conn.cursor() as cs:
                    cs.execute(query)
                    outbound_rows = list(cs.fetchall())

                cumul_offset = dt.timedelta(0)
                for row in outbound_rows:
                    timetable["entries"].append(
                        {
                            "departing_station": row[1],
                            "departure": (start_time + cumul_offset).time().isoformat(),
                        }
                    )
                    # Add travel time and a 60-second dwell time at the station.
                    cumul_offset += dt.timedelta(seconds=round(float(row[-1]) + 60))

                # Add the final arrival entry for the outbound trip.
                final_station_name = outbound_rows[-1][3] if outbound_rows else None
                if final_station_name:
                    timetable["entries"].append(
                        {
                            "departing_station": final_station_name,
                            "departure": (start_time + cumul_offset).time().isoformat(),
                        }
                    )
                if (start_time + cumul_offset).time().hour < hour_offset:
                    raise ValueError
                timetables.append(timetable)

                # --- Inbound (Reverse) Trip ---
                reverse_timetable = timetable | {
                    "reporting_number": f"{prefix}-{unit:03d}-R",
                    "entries": [],
                }
                # Start the return trip after a 120-second turnaround time.
                reverse_start_time = (
                    start_time + cumul_offset + dt.timedelta(seconds=120)
                )

                with conn.cursor() as cs:
                    # Reuse the query but reverse the order of stations.
                    reverse_query = query.replace(
                        "ORDER BY ord1;", "ORDER BY ord1 DESC;"
                    )
                    cs.execute(reverse_query)
                    inbound_rows = list(cs.fetchall())

                cumul_offset = dt.timedelta(0)
                for row in inbound_rows:
                    reverse_timetable["entries"].append(
                        {
                            "departing_station": row[
                                3
                            ],  # Departing station is now the second station in the pair
                            "departure": (reverse_start_time + cumul_offset)
                            .time()
                            .isoformat(),
                        }
                    )
                    cumul_offset += dt.timedelta(seconds=round(float(row[-1]) + 60))

                final_station_name = inbound_rows[-1][1] if inbound_rows else None
                if final_station_name:
                    reverse_timetable["entries"].append(
                        {
                            "departing_station": final_station_name,
                            "departure": (reverse_start_time + cumul_offset)
                            .time()
                            .isoformat(),
                        }
                    )
                if (start_time + cumul_offset).time().hour < hour_offset:
                    raise ValueError
                timetables.append(reverse_timetable)

                # FIX: Update this unit's next departure time to be its arrival from the return trip.
                # This ensures its next run is scheduled after the current one is complete.
                unit_next_departure[unit] = reverse_start_time + cumul_offset

        except ValueError:
            # This will be triggered if scheduling goes past the allowed hours, breaking the loop for the line.
            break

# --- Final Output and File Write ---
# (This part remains unchanged)
for idx, timetable in enumerate(timetables):
    train_obj = next(
        t for t in trains if timetable["train_family"] == t["name_english"]
    )
    is_outbound = idx % 2 == 0
    departure_entry_index = 0 if is_outbound else -1

    if timetable["unit"] == 1:
        t = timetable["entries"][departure_entry_index]["departure"]
        print(f"{timetable['line']} first {idx}. {t}")
    elif timetable["unit"] == len(train_obj["trains"]):
        t = timetable["entries"][departure_entry_index]["departure"]
        print(f"{timetable['line']} last {idx}. {t}")

with open("tmp.json", "w") as f:
    json.dump(timetables, f, ensure_ascii=False, indent=4)

print("\nTimetable generation complete. Check 'tmp.json'.")
