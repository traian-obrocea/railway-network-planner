extends Node2D

const API_URL = "http://127.0.0.1:5000/simulation_data"  # Backend API

var stations = {}
var lines = {}


var simulation_time := 0.0
var simulation_speed := 10.0
var all_trains = []  # All timetables from API
var active_trains = []  # Trains that have been spawned
@onready var time_label := $UI/TimerContainer/TimerLabel
@onready var pause_button := $UI/TimerContainer/PauseButton
@onready var speed_toggle_button := $UI/TimerContainer/SpeedToggle
var is_paused := false
var is_hi_speed := false

var start_time_string := "05:59:00"

const END_TIME = 86399

func parse_time(time_str):
    var parts = time_str.split(":")
    return int(parts[0]) * 3600 + int(parts[1]) * 60 + float(parts[2])

func _ready():
    simulation_time = parse_time(start_time_string)
    load_simulation_data()
    pause_button.pressed.connect(_on_pause_button_pressed)
    speed_toggle_button.pressed.connect(_on_speed_toggle_button_pressed)
    
func _on_speed_toggle_button_pressed():
    is_hi_speed = !is_hi_speed
    simulation_speed = 10.0 if not is_hi_speed else 100.0
    speed_toggle_button.text = "100x" if is_hi_speed else "10x"

func _on_pause_button_pressed():
    is_paused = !is_paused
    pause_button.text = "Resume" if is_paused else "Pause"

    for train in $TrainLayer.get_children():
        if train.has_method("set_paused"):
            train.set_paused(is_paused)
                
func _process(delta):
    if is_paused:
        return
        
    simulation_time += delta * simulation_speed
    if simulation_time >= END_TIME:
        simulation_time = 0
        if not is_paused:
            _on_pause_button_pressed()
    spawn_due_trains()
    update_time_display()
    update_active_trains()
    
func update_time_display():
    var hours = int(simulation_time) / 3600
    var minutes = (int(simulation_time) % 3600) / 60
    var seconds = int(simulation_time) % 60
    var time_string = "%02d:%02d:%02d" % [hours, minutes, seconds]
    time_label.text = "Time: " + time_string

func spawn_due_trains():
    # Filter and spawn trains whose first scheduled time has passed but haven't been spawned yet
    var remaining_trains = []
    for train_data in all_trains:
        var entries = train_data["entries"]
        if entries.size() == 0:
            continue
        var first_departure = parse_time(entries[0]["departure"])
        if first_departure <= simulation_time:
            var t = preload("res://train.gd").new()
            t.setup(train_data, stations)
            $TrainLayer.add_child(t)
            active_trains.append(t)
        else:
            remaining_trains.append(train_data)
    all_trains = remaining_trains  # Keep only the ones that haven't started yet
    
func update_active_trains():
    for train in active_trains:
        if train and train.is_inside_tree():
            train.update_position(simulation_time)


func load_simulation_data():
    var http = HTTPRequest.new()
    add_child(http)
    http.request(API_URL)
    http.request_completed.connect(_on_http_request_completed)

func _on_http_request_completed(_result, _response_code, _headers, body):
    var data = JSON.parse_string(body.get_string_from_utf8())
    if data:
        stations = data["stations"]
        lines = data["lines"]
        all_trains = data["timetables"]
        draw_map()
        fit_camera_to_objects()
    else:
        push_error("Failed to load data")

func draw_map():
    var line_layer = $LineLayer
    for line in lines:
        var color = Color(lines[line]["color"])
        var points = []
        for stop in lines[line]["stops"]:
            var station = stations[str(int(stop["station_id"]))]
            points.append(Vector2(station["x"], station["y"]))
        var line2d = Line2D.new()
        line2d.points = points
        line2d.width = 4
        line2d.default_color = color
        line_layer.add_child(line2d)

    var station_layer = $StationLayer
    for station_id in stations.keys():
        var s = stations[station_id]
        var label = Label.new()
        label.text = s["name"]
        label.position = Vector2(s["x"], s["y"]) + Vector2(5, 0)
        label.z_index = 1
        label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
        label.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
        var circle = ColorRect.new()
        circle.color = Color.WHITE
        circle.size = Vector2(5, 5)
        circle.position = Vector2(s["x"], s["y"])
        circle.z_index = 0
        station_layer.add_child(circle)
        station_layer.add_child(label)

func fit_camera_to_objects():
    var stations_positions = []
    for station_id in stations.keys():
        var s = stations[station_id]
        stations_positions.append(Vector2(s["x"], s["y"]))
    
    if stations_positions.size() == 0:
        return

    var min_pos = stations_positions[0]
    var max_pos = stations_positions[0]
    for pos in stations_positions:
        min_pos.x = min(min_pos.x, pos.x)
        min_pos.y = min(min_pos.y, pos.y)
        max_pos.x = max(max_pos.x, pos.x)
        max_pos.y = max(max_pos.y, pos.y)
    
    var bounding_center = (min_pos + max_pos) * 0.5
    print(bounding_center)
    $MainCamera.boundary_X = max_pos.x * 1.2;
    $MainCamera.boundary_Y = max_pos.y * 1.2;
    $MainCamera.target_position = bounding_center
