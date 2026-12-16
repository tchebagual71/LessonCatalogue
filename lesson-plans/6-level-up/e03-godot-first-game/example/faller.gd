extends Area2D
# One falling thing. It is either a shard (collect it) or a block (dodge it).
# The spawner in main.gd sets is_shard and fall_speed before adding it to the scene.

@export var is_shard: bool = false
@export var fall_speed: float = 200.0

const SHARD_COLOR := Color(1.0, 0.85, 0.2)
const BLOCK_COLOR := Color(0.95, 0.3, 0.25)


func _ready() -> void:
	if is_shard:
		$Shape.color = SHARD_COLOR
		# A diamond.
		$Shape.polygon = PackedVector2Array([
			Vector2(0, -16), Vector2(12, 0), Vector2(0, 16), Vector2(-12, 0),
		])
	else:
		$Shape.color = BLOCK_COLOR
		# A square.
		$Shape.polygon = PackedVector2Array([
			Vector2(-16, -16), Vector2(16, -16), Vector2(16, 16), Vector2(-16, 16),
		])


func _physics_process(delta: float) -> void:
	position.y += fall_speed * delta
	# Once it is below the window nobody can see it: remove it.
	if position.y > get_viewport_rect().size.y + 40.0:
		queue_free()
