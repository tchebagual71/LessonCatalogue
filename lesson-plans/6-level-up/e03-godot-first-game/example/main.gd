extends Node2D
# The game: spawns falling things, keeps the score, ends and restarts the game.

const FALLER_SCENE := preload("res://faller.tscn")

@export var shard_chance: float = 0.35
@export var start_fall_speed: float = 200.0
@export var speed_per_point: float = 8.0

var score := 0
var game_over := false

@onready var player: CharacterBody2D = $Player
@onready var spawn_timer: Timer = $SpawnTimer
@onready var score_label: Label = $HUD/ScoreLabel
@onready var message_label: Label = $HUD/MessageLabel


func _ready() -> void:
	score_label.text = "Score: 0"
	message_label.hide()


# Connected in the editor: SpawnTimer's "timeout" signal calls this.
func _on_spawn_timer_timeout() -> void:
	var x := randf_range(24.0, get_viewport_rect().size.x - 24.0)
	spawn_faller(randf() < shard_chance, Vector2(x, -24.0))


func spawn_faller(is_shard: bool, at: Vector2) -> Area2D:
	var faller := FALLER_SCENE.instantiate()
	faller.is_shard = is_shard
	faller.fall_speed = start_fall_speed + speed_per_point * score
	faller.position = at
	# Connected in code: when a body enters this faller, call our function.
	# bind() adds the faller itself as an extra argument.
	faller.body_entered.connect(_on_faller_body_entered.bind(faller))
	add_child(faller)
	return faller


func _on_faller_body_entered(body: Node2D, faller: Area2D) -> void:
	if game_over or body != player:
		return
	if faller.is_shard:
		score += 1
		score_label.text = "Score: %d" % score
		faller.queue_free()
	else:
		end_game()


func end_game() -> void:
	game_over = true
	player.alive = false
	spawn_timer.stop()
	message_label.text = "Hit!  Final score: %d\nPress Enter to play again" % score
	message_label.show()


func _unhandled_input(event: InputEvent) -> void:
	# ui_accept is a built-in action: Enter or Space.
	if game_over and event.is_action_pressed("ui_accept"):
		get_tree().reload_current_scene()
