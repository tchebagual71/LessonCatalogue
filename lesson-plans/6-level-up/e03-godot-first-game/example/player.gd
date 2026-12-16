extends CharacterBody2D
# The player: a square you move with the arrow keys.

@export var speed: float = 320.0

const HALF_SIZE := 18.0

var alive := true


func _physics_process(_delta: float) -> void:
	if not alive:
		return

	# ui_left, ui_right, ui_up and ui_down are built-in actions (the arrow keys).
	var direction := Input.get_vector("ui_left", "ui_right", "ui_up", "ui_down")
	velocity = direction * speed
	move_and_slide()

	# Keep the whole square inside the window.
	var screen := get_viewport_rect().size
	position = position.clamp(
		Vector2(HALF_SIZE, HALF_SIZE),
		screen - Vector2(HALF_SIZE, HALF_SIZE)
	)
