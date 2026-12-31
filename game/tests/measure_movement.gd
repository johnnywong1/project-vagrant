## Prints how the player's movement measures up: speed, jump height, airtime, distance.
## Not a pass/fail test. Run it before and after tuning and compare the numbers:
##   godot --headless --fixed-fps 60 --path . res://game/tests/measure_movement.tscn
extends Node2D

const TILE := 16.0

var _player: Player


func _ready() -> void:
	var ground := StaticBody2D.new()
	ground.collision_layer = 1
	var rect := RectangleShape2D.new()
	rect.size = Vector2(4000, 32)
	var shape := CollisionShape2D.new()
	shape.shape = rect
	shape.position = Vector2(0, 16)
	ground.add_child(shape)
	add_child(ground)
	_player = Player.new()
	_player.scripted = true
	_player.position = Vector2(-1500, -1)
	add_child(_player)
	_measure.call_deferred()


func _step() -> void:
	await get_tree().physics_frame


func _wait(frames: int) -> void:
	for i: int in frames:
		await _step()


## Jumps with the current want_dir. Returns airtime in frames, peak height and distance in px.
func _jump() -> Dictionary:
	var from: Vector2 = _player.position
	var top: float = from.y
	var frames: int = 0
	_player.want_jump = true
	while frames < 600:
		await _step()
		frames += 1
		top = minf(top, _player.position.y)
		if frames > 3 and _player.is_on_floor():
			break
	return {"frames": frames, "height": from.y - top, "distance": _player.position.x - from.x}


func _measure() -> void:
	var hz: float = Engine.physics_ticks_per_second
	await _wait(30)

	var speeds: Array[float] = []
	_player.want_dir = 1.0
	for i: int in 90:
		await _step()
		speeds.append(_player.velocity.x)
	var top_speed: float = speeds.max()
	var ramp: int = 0
	while speeds[ramp] < top_speed * 0.95:
		ramp += 1

	var running: Dictionary = await _jump()

	_player.want_dir = 0.0
	var stop_from: float = _player.position.x
	await _wait(60)
	var slide: float = _player.position.x - stop_from
	var standing: Dictionary = await _jump()

	print("MEASURE top speed        %.0f px/s (%.1f tiles/s)" % [top_speed, top_speed / TILE])
	print("MEASURE time to 95%%      %.0f ms" % (ramp * 1000.0 / hz))
	print("MEASURE stopping slide   %.1f px" % slide)
	print("MEASURE jump height      %.1f px (%.2f tiles)" % [standing["height"], standing["height"] / TILE])
	print("MEASURE jump airtime     %.0f ms" % (standing["frames"] * 1000.0 / hz))
	print("MEASURE running jump     %.1f px (%.2f tiles)" % [running["distance"], running["distance"] / TILE])
	get_tree().quit()
