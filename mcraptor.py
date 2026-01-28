import datetime as dt
from collections import defaultdict
from copy import deepcopy
from typing import Any, Optional

from dotenv import load_dotenv
from psycopg.rows import dict_row

from database import get_db


class Label:
    def __init__(
        self,
        criteria: dict[str, Any],
        parent: Optional["Label"] = None,
        connection_info: dict | None = None,
    ):
        self.criteria = criteria
        self.parent = parent
        self.connection_info = connection_info

    def dominates(self, other: "Label", criteria_config: dict[str, str]) -> bool:
        for key, direction in criteria_config.items():
            if direction == "min" and self.criteria[key] > other.criteria[key]:
                return False
            if direction == "max" and self.criteria[key] < other.criteria[key]:
                return False
        return True

    def __repr__(self) -> str:
        return f"Label({self.criteria})"


class McRAPTOR:
    MAX_TRIPS = 8
    WALKING_SPEED_MPS = 1.4
    MAX_WALK_DISTANCE_METERS = 500
    MINIMUM_CONNECTION_TIME = dt.timedelta(minutes=1)

    CRITERIA_CONFIG = {
        "arrival_time": "min",
        "num_trips": "min",
    }

    @classmethod
    def load(cls):
        stops, lines, trips, stop_times = load_data()
        return cls(stops, lines, trips, stop_times)

    def __init__(self, stops, lines, trips, stop_times):
        self.stops = stops
        self._preprocess_network_data(lines, trips, stop_times)
        self.footpaths = self._generate_footpaths()
        print("Initialization complete.")

    def _preprocess_network_data(self, lines: dict, trips: dict, stop_times: dict):
        self.routes = {}
        self.routes_by_stop = defaultdict(list)
        self.stop_positions = {}
        self.trips_by_route = defaultdict(list)
        self.trip_schedules = defaultdict(list)

        for line_id, stop_list in lines.items():
            if not stop_list:
                continue

            fwd_route_id = f"{line_id}-fwd"
            self.routes[fwd_route_id] = stop_list

            rev_route_id = f"{line_id}-rev"
            self.routes[rev_route_id] = list(reversed(stop_list))

        for route_id, stop_list in self.routes.items():
            for i, stop_id in enumerate(stop_list):
                if route_id not in self.routes_by_stop[stop_id]:
                    self.routes_by_stop[stop_id].append(route_id)
                self.stop_positions[(route_id, stop_id)] = i

        for trip_id, st_times in stop_times.items():
            sorted_times = sorted(st_times, key=lambda x: x["departure"])

            trip_stop_sequence = [event["station_id"] for event in sorted_times]
            if len(trip_stop_sequence) < 2:
                continue

            original_line_id = trips[trip_id]["line_id"]
            canonical_fwd_stops = lines.get(original_line_id)

            if not canonical_fwd_stops:
                continue

            stop_index_map = {
                stop_id: i for i, stop_id in enumerate(canonical_fwd_stops)
            }

            first_stop_idx = stop_index_map.get(trip_stop_sequence[0])
            second_stop_idx = stop_index_map.get(trip_stop_sequence[1])

            if first_stop_idx is not None and second_stop_idx is not None:
                if first_stop_idx < second_stop_idx:
                    directional_route_id = f"{original_line_id}-fwd"
                else:
                    directional_route_id = f"{original_line_id}-rev"

                self.trips_by_route[directional_route_id].append(trip_id)

                schedule = []
                for departure_event in sorted_times:
                    arrival_time = departure_event["departure"]
                    schedule.append(
                        {
                            "stop_id": departure_event["station_id"],
                            "arrival": arrival_time,
                            "departure": departure_event["departure"],
                        }
                    )
                self.trip_schedules[trip_id] = schedule

    def _generate_footpaths(self) -> dict[int, list[tuple[int, dt.timedelta]]]:
        return defaultdict(list)

    def _add_to_bag(self, bag: list[Label], new_label: Label) -> bool:
        is_dominated = any(
            existing_label.dominates(new_label, self.CRITERIA_CONFIG)
            for existing_label in bag
        )
        if is_dominated:
            return False
        original_size = len(bag)
        bag[:] = [
            label
            for label in bag
            if not new_label.dominates(label, self.CRITERIA_CONFIG)
        ]
        bag.append(new_label)

        return len(bag) != original_size or not any(
            new_label.dominates(l, self.CRITERIA_CONFIG)
            for l in bag
            if l is not new_label
        )

    def run(
        self,
        start_station_id: int,
        end_station_id: int,
        departure_time: dt.datetime,
    ) -> list[Label]:
        # bags[k][stop_id] stores the Pareto-optimal labels for journeys with k trips to that stop
        bags: dict[int, dict[int, list[Label]]] = defaultdict(lambda: defaultdict(list))
        # best_bags[stop_id] stores the overall best labels to a stop across all rounds
        best_bags: dict[int, list[Label]] = defaultdict(list)

        # Initialization
        initial_criteria = {"arrival_time": departure_time, "num_trips": 0}
        initial_label = Label(criteria=initial_criteria)
        self._add_to_bag(bags[0][start_station_id], initial_label)
        self._add_to_bag(best_bags[start_station_id], deepcopy(initial_label))

        # Main algorithm rounds
        for k in range(1, self.MAX_TRIPS + 1):
            print(f"\n--- Round {k} ({k - 1} transfers) ---")

            stops_reached_in_prev_round = bags[k - 1].keys()
            if not stops_reached_in_prev_round:
                print("No new stops reached. Halting.")
                break

            # Stage 1: Accumulate routes serving the stops reached in the previous round
            routes_to_scan = self._get_routes_for_stops(stops_reached_in_prev_round)
            print(f"Scanning {len(routes_to_scan)} routes.")

            marked_stops_this_round = set()

            # Stage 2: Traverse each route to find new journeys
            for route_id in routes_to_scan.keys():
                for boarding_stop_idx, boarding_stop_id in enumerate(
                    self.routes[route_id]
                ):
                    if boarding_stop_id not in bags[k - 1]:
                        continue

                    for prev_round_label in bags[k - 1][boarding_stop_id]:
                        arrival_at_platform = prev_round_label.criteria["arrival_time"]

                        ready_to_depart_at = (
                            arrival_at_platform + self.MINIMUM_CONNECTION_TIME
                        )

                        earliest_trip_id = None
                        earliest_trip_time = dt.datetime(
                            2026, 1, 1, tzinfo=dt.timezone.utc
                        )

                        for trip_id in self.trips_by_route.get(route_id, []):
                            trip_schedule = self.trip_schedules.get(trip_id, [])
                            if (
                                boarding_stop_idx < len(trip_schedule)
                                and trip_schedule[boarding_stop_idx]["stop_id"]
                                == boarding_stop_id
                            ):
                                departure_event = trip_schedule[boarding_stop_idx]
                                if (
                                    ready_to_depart_at
                                    <= departure_event["departure"]
                                    < earliest_trip_time
                                ):
                                    earliest_trip_id = trip_id
                                    earliest_trip_time = departure_event["departure"]

                        if earliest_trip_id:
                            trip_schedule = self.trip_schedules.get(
                                earliest_trip_id, []
                            )
                            for arrival_stop_idx in range(
                                boarding_stop_idx + 1, len(trip_schedule)
                            ):
                                arrival_event = trip_schedule[arrival_stop_idx]
                                arrival_stop_id = arrival_event["stop_id"]

                                new_criteria = {
                                    "arrival_time": arrival_event["arrival"],
                                    "num_trips": k,
                                }

                                is_dominated_by_target = any(
                                    target_label.dominates(
                                        Label(criteria=new_criteria),
                                        self.CRITERIA_CONFIG,
                                    )
                                    for target_label in best_bags[end_station_id]
                                )
                                if is_dominated_by_target:
                                    continue

                                connection = {
                                    "type": "trip",
                                    "route_id": route_id,
                                    "trip_id": earliest_trip_id,
                                    "from_stop_id": boarding_stop_id,
                                    "to_stop_id": arrival_stop_id,
                                }
                                new_label = Label(
                                    criteria=new_criteria,
                                    parent=prev_round_label,
                                    connection_info=connection,
                                )

                                if self._add_to_bag(
                                    bags[k][arrival_stop_id], new_label
                                ) and self._add_to_bag(
                                    best_bags[arrival_stop_id], deepcopy(new_label)
                                ):
                                    marked_stops_this_round.add(arrival_stop_id)

            print(
                f"Stops updated after route traversal: {len(marked_stops_this_round)}"
            )

        return best_bags.get(end_station_id, [])

    def _get_routes_for_stops(self, stops: set[int]) -> dict[int, int]:
        """Find all routes passing through a set of stops."""
        routes_to_scan = {}
        for stop_id in stops:
            for route_id in self.routes_by_stop.get(stop_id, []):
                if route_id not in routes_to_scan:
                    routes_to_scan[route_id] = stop_id
        return routes_to_scan

    def reconstruct_journey(self, final_label: Label) -> list[dict]:
        """Reconstructs a single journey from the final label by following parent pointers."""
        path = []
        curr = final_label
        while curr is not None and curr.parent is not None:
            path.append(curr.connection_info)
            path[-1]["route_id"] = int(path[-1]["route_id"].split("-")[0])
            curr = curr.parent
        return list(reversed(path))


def fetch_all(cursor, query):
    cursor.execute(query)
    return cursor.fetchall()


def load_data():
    with get_db() as conn:
        with conn.cursor(row_factory=dict_row) as cur:
            station_rows = fetch_all(
                cur,
                """
                SELECT 
                    station_id, 
                    english_name, 
                    ST_X(location::geometry) AS lon,
                    ST_Y(location::geometry) AS lat
                FROM train_travel.station;
            """,
            )

            stops = {
                row["station_id"]: {
                    "name": row["english_name"],
                    "lat": row["lat"],
                    "lon": row["lon"],
                }
                for row in station_rows
            }

            line_stop_rows = fetch_all(
                cur,
                """
                SELECT 
                    l.line_id,
                    ls.station_id,
                    ls.ordinal
                FROM train_travel.line l
                JOIN line_stop ls ON l.line_id = ls.line_id
                ORDER BY l.line_id, ls.ordinal;
            """,
            )

            lines = defaultdict(list)
            for row in line_stop_rows:
                lines[row["line_id"]].append(row["station_id"])

            trip_rows = fetch_all(
                cur,
                """
                SELECT 
                    timetable_id AS trip_id,
                    line_id
                FROM train_travel.timetable;
            """,
            )

            trips = {row["trip_id"]: {"line_id": row["line_id"]} for row in trip_rows}

            stop_time_rows = fetch_all(
                cur,
                """
                SELECT 
                    te.timetable_id AS trip_id,
                    te.station_id,
                    te.departure
                FROM train_travel.timetable_entries te
                JOIN train_travel.timetable t ON te.timetable_id = t.timetable_id
                ORDER BY te.timetable_id, te.departure;
            """,
            )

            stop_times = defaultdict(list)
            for row in stop_time_rows:
                stop_times[row["trip_id"]].append(
                    {
                        "station_id": row["station_id"],
                        "departure": dt.datetime.combine(
                            dt.date(2025, 1, 1),
                            row["departure"],
                            tzinfo=dt.timezone.utc,
                        ),
                    }
                )

    return stops, lines, trips, stop_times


if __name__ == "__main__":
    load_dotenv()
    stops, lines, trips, stop_times = load_data()

    router = McRAPTOR(stops, lines, trips, stop_times)
    start = 102
    end = 89
    departure_time = dt.datetime(2025, 1, 1, 8, 0, 00, tzinfo=dt.timezone.utc)

    final_journeys = router.run(start, end, departure_time)
    print(f"\nFound {len(final_journeys)} Pareto-optimal journeys:")
    for i, label in enumerate(final_journeys):
        print(f"\n--- Journey {i + 1} ---")
        print(f"  Arrival Time: {label.criteria['arrival_time'].strftime('%H:%M:%S')}")
        print(f"  Number of Trips: {label.criteria['num_trips']}")

        path = router.reconstruct_journey(label)
        if path:
            print("  Path:")
            for leg in path:
                if leg["type"] == "trip":
                    print(
                        f"    - Take trip {leg['trip_id']} on route {leg['route_id']} from '{stops[leg['from_stop_id']]['name']}' to '{stops[leg['to_stop_id']]['name']}'"
                    )
                elif leg["type"] == "walk":
                    print(
                        f"    - Walk from '{stops[leg['from_stop_id']]['name']}' to '{stops[leg['to_stop_id']]['name']}'"
                    )
        else:
            print("  Direct departure from start.")
