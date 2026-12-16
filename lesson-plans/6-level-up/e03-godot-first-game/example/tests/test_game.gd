extends SceneTree
# Headless checks for Shard Rush. Run from the example folder:
#   godot --headless --path . -s tests/test_game.gd
# Prints one line per check and exits with the number of failed checks.

var failures := 0


func _initialize() -> void:
	_run()


func check(ok: bool, what: String) -> void:
	if ok:
		print("PASS  ", what)
	else:
		failures += 1
		print("FAIL  ", what)


func wait_physics(frames: int) -> void:
	for i in frames:
		await physics_frame


func _run() -> void:
	var main: Node = load("res://main.tscn").instantiate()
	root.add_child(main)
	current_scene = main
	await wait_physics(2)

	var player: CharacterBody2D = main.get_node("Player")
	var timer: Timer = main.get_node("SpawnTimer")
	var score_label: Label = main.get_node("HUD/ScoreLabel")
	var message: Label = main.get_node("HUD/MessageLabel")
	# Stop random spawns so the test decides what falls where.
	timer.stop()

	check(score_label.text == "Score: 0", "score starts at 0")
	check(not message.visible, "message is hidden at the start")

	# 1. Movement: hold right for 10 physics frames.
	var start_x := player.position.x
	Input.action_press("ui_right")
	await wait_physics(10)
	Input.action_release("ui_right")
	await wait_physics(1)
	check(player.position.x > start_x + 20.0, "holding right moves the player right (moved %.1f px)" % (player.position.x - start_x))

	# 2. Clamp: hold right long enough to reach the edge.
	Input.action_press("ui_right")
	await wait_physics(120)
	Input.action_release("ui_right")
	await wait_physics(1)
	check(is_equal_approx(player.position.x, 720.0 - 18.0), "player stops at the right edge (x = %.1f)" % player.position.x)

	# 3. A shard on top of the player: score goes up and the shard is removed.
	var shard: Area2D = main.spawn_faller(true, player.position)
	shard.fall_speed = 0.0
	await wait_physics(4)
	check(main.score == 1, "touching a shard adds 1 to the score (score = %d)" % main.score)
	check(score_label.text == "Score: 1", "the label shows the new score")
	check(not is_instance_valid(shard), "the collected shard is removed")
	check(not main.game_over, "a shard does not end the game")

	# 4. A block that misses: nothing happens and it deletes itself off screen.
	var miss: Area2D = main.spawn_faller(false, Vector2(60, 500))
	miss.fall_speed = 2000.0
	await wait_physics(10)
	check(not main.game_over, "a block that misses does not end the game")
	check(not is_instance_valid(miss), "a faller below the window is removed")

	# 5. A block on top of the player: game over.
	var block: Area2D = main.spawn_faller(false, player.position)
	block.fall_speed = 0.0
	await wait_physics(4)
	check(main.game_over, "touching a block ends the game")
	check(message.visible and message.text.contains("Final score: 1"), "the message shows the final score")
	check(timer.is_stopped(), "spawning stops after game over")

	# 6. After game over the player cannot move and shards do not score.
	var frozen_x := player.position.x
	Input.action_press("ui_left")
	await wait_physics(10)
	Input.action_release("ui_left")
	check(is_equal_approx(player.position.x, frozen_x), "the player cannot move after game over")
	var late: Area2D = main.spawn_faller(true, player.position)
	late.fall_speed = 0.0
	await wait_physics(4)
	check(main.score == 1, "shards do not score after game over")

	# 7. Restart: Enter reloads the scene with a fresh score.
	var press := InputEventAction.new()
	press.action = "ui_accept"
	press.pressed = true
	Input.parse_input_event(press)
	await wait_physics(4)
	var fresh: Node = current_scene
	check(fresh != null and fresh != main, "Enter after game over loads a fresh scene")
	if fresh != null and fresh != main:
		check(fresh.score == 0 and not fresh.game_over, "the fresh scene starts at score 0, not game over")
		check(fresh.get_node("HUD/ScoreLabel").text == "Score: 0", "the fresh label says Score: 0")

	print("%d failed" % failures)
	quit(failures)
