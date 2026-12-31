## The game screen: builds the level, spawns everyone, follows the player, restarts the level on death
## and moves on to the next level when `Doors` says so.
extends Node2D

const KINDS := {"g": "goblin", "w": "wolf"}

var level: Level
var player: Player
var _restart_in: float = 1.5
var doze: bool = true  # tests turn this off
var doors := Doors.new()
var _curtain := ColorRect.new()


func _ready() -> void:
	level = Level.new()
	add_child(level)
	level.load_level(Game.level_path)
	player = Player.new()
	player.position = level.spawns["P"][0]
	add_child(player)
	if Game.carried_hp > 0:  # came here through a door, not by dying
		player.hp = Game.carried_hp
		Game.carried_hp = 0
	_cast_shadow(player)
	for crow: Crow in level.crows:
		crow.player = player
	for letter: String in KINDS:
		for at: Vector2 in level.spawns.get(letter, []):
			spawn(KINDS[letter], at)
	var push := Pushboxes.new()
	push.player = player
	add_child(push)
	var senses := SensesView.new()
	senses.player = player
	add_child(senses)
	var audio := GameAudio.new()
	audio.player = player
	add_child(audio)
	var camera := Camera2D.new()
	camera.position = Vector2(0, -28)
	camera.limit_left = 0
	camera.limit_top = 0
	camera.limit_right = level.size_px.x
	camera.limit_bottom = level.size_px.y
	player.add_child(camera)
	var layer := CanvasLayer.new()
	var hud := Hud.new()
	hud.player = player
	hud.senses = senses
	layer.add_child(hud)
	_curtain.color = Color("0b090e")
	_curtain.size = Vector2(384, 216)
	_curtain.mouse_filter = Control.MOUSE_FILTER_IGNORE
	layer.add_child(_curtain)
	add_child(layer)
	doors.player = player
	doors.level = level
	doors.curtain = _curtain
	doors.went_through.connect(_travel)
	add_child(doors)
	doors.arrive(Game.came_from)
	Game.came_from = ""
	create_tween().tween_property(_curtain, "modulate:a", 0.0, 0.4)
	if Game.has_flag("--play-test"):
		add_child(load("res://game/tests/play_tests.gd").new())


func spawn(kind: String, at: Vector2) -> Enemy:
	var enemy: Enemy = Wolf.new() if kind == "wolf" else Goblin.new()
	enemy.target = player
	enemy.position = at
	enemy.add_to_group(&"enemies")
	enemy.facing = -1
	add_child(enemy)
	_cast_shadow(enemy)
	if not doze:
		enemy.awake_for = Vector2.ZERO
	return enemy


func _cast_shadow(actor: Actor) -> void:
	actor.add_to_group(&"casts_shadow")
	BodyShadow.give(actor)


func _travel(next: String) -> void:
	if Game.has_flag("--play-test"):
		return
	Game.carried_hp = player.hp
	Game.came_from = Game.level_path.get_file().get_basename()
	Game.level_path = Game.LEVELS % next
	get_tree().reload_current_scene()


func _process(delta: float) -> void:
	if Game.has_flag("--play-test") or doors.busy:
		return
	if player.dead or player.position.y > level.size_px.y + 64:
		_restart_in -= delta
	if _restart_in <= 0.0 or Input.is_action_just_pressed("restart"):
		get_tree().reload_current_scene()
