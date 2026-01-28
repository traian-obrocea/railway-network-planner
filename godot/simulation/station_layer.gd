extends Node2D

@onready var station_layer = self
@onready var camera: Camera2D = $"../MainCamera"


const ZOOM_THRESHOLD := 0.5
const LABEL_BASE_SCALE := 1.0
const MAX_SCREEN_DISTANCE := 200.0  # pixels

func _process(_delta):
    var current_zoom := camera.zoom.x
    var mouse_screen_pos := get_viewport().get_mouse_position()

    for label in get_children():
        if label is Label:
            var label_screen_pos = camera.get_viewport().get_screen_transform() * get_global_transform_with_canvas() * label.global_position
            var distance_to_mouse = mouse_screen_pos.distance_to(label_screen_pos)

            var visible = current_zoom >= ZOOM_THRESHOLD and distance_to_mouse <= MAX_SCREEN_DISTANCE
            label.visible = visible

            if visible:
                label.scale = Vector2.ONE * (LABEL_BASE_SCALE / current_zoom)
