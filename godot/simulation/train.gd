extends Node2D

var schedule = []
var current_index = 0
var timer := 0.0
var speed := 1.0
var is_paused := false

func _ready():    
    var height = 10
    var width = 5
    var train_dot = ColorRect.new()
    train_dot.color = Color(1, 1, 0)
    train_dot.size = Vector2(height, width)
    train_dot.position = Vector2(-height/2, -width/2)
    train_dot.z_index = 3
    var train_outline = ColorRect.new()
    train_outline.color = Color.LIGHT_BLUE
    train_outline.size = Vector2(height + 2, width + 2)
    train_outline.position = Vector2(-(height+2)/2, -(width+2)/2)
    train_outline.z_index = 2
    add_child(train_dot)
    add_child(train_outline)


func setup(train_data, station_data):
    schedule.clear()
    for entry in train_data["entries"]:
        var station = station_data[str(int(entry["station_id"]))]
        schedule.append({
            "time": parse_time(entry["departure"]),
            "position": Vector2(station["x"], station["y"])
        })
    position = schedule[0]["position"]


func parse_time(time_str):
    var parts = time_str.split(":")
    return int(parts[0]) * 3600 + int(parts[1]) * 60 + float(parts[2])

func set_paused(p):
    is_paused = p

func update_position(sim_time):
    if schedule.size() < 2:
        return

    if sim_time < schedule[0]["time"]:
        position = schedule[0]["position"]
        return

    if sim_time > schedule[-1]["time"]:
        queue_free()
        return

    for i in range(schedule.size() - 1):
        var current = schedule[i]
        var next = schedule[i + 1]
        var projected_arrival = float(next["time"]-60)
        if sim_time >= current["time"] and sim_time <= projected_arrival:
            var t = (sim_time - current["time"]) / float(projected_arrival - current["time"])
            var from_pos = current["position"]
            var to_pos = next["position"]
            position = from_pos.lerp(to_pos, t)

            var direction = to_pos - from_pos
            rotation = direction.angle()
            return
        elif sim_time <= next["time"]:
            position = next["position"]

            if i + 2 < schedule.size():
                var future_direction = schedule[i + 2]["position"] - next["position"]
                rotation = future_direction.angle()
            return
