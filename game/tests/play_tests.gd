## Drives the real game and checks movement, combat and the wolf's pounce:
##   godot --headless --path . -- --play-test
extends Node

var _passed: int = 0
var _failed: int = 0


func _ready() -> void:
	_run.call_deferred()


func check(ok: bool, what: String) -> void:
	if ok:
		_passed += 1
	else:
		_failed += 1
		print("FAIL ", what)


func _frames(count: int) -> void:
	for i: int in count:
		await get_tree().physics_frame


func _swing(player: Player) -> void:
	player.want_attack = true
	await _frames(45)


func _run() -> void:
	var world: Node = get_parent()
	var player: Player = world.get("player")
	player.scripted = true
	for node: Node in get_tree().get_nodes_in_group(&"enemies"):
		node.queue_free()
	await _frames(30)
	check(player.is_on_floor(), "player lands on the floor")

	var start: Vector2 = player.position
	player.want_dir = 1.0
	await _frames(30)
	player.want_dir = 0.0
	check(player.position.x > start.x + 20.0, "walks right, moved %.0f px" % (player.position.x - start.x))
	await _frames(10)
	var ground: float = player.position.y
	player.want_jump = true
	await _frames(12)
	check(player.position.y < ground - 20.0, "jumps, rose %.0f px" % (ground - player.position.y))
	await _frames(60)

	var goblin: Goblin = world.call("spawn", "goblin", player.position + Vector2(20, 0))
	goblin.ai_on = false
	await _frames(10)
	player.face(1)
	await _swing(player)
	check(goblin.hp == 1, "one swing takes one health from the goblin, has %d" % goblin.hp)
	goblin.position = player.position + Vector2(20, 0)
	await _frames(5)
	await _swing(player)
	check(not is_instance_valid(goblin) or goblin.dead, "a second swing kills it")

	player.hp = player.max_hp
	var wolf: Wolf = world.call("spawn", "wolf", player.position + Vector2(110, 0))
	wolf.ai_on = false
	await _frames(20)
	wolf.face(-1)
	var from: Vector2 = wolf.position
	var top: float = from.y
	wolf.start_attack("pounce", 110.0)
	for i: int in 90:
		await get_tree().physics_frame
		top = minf(top, wolf.position.y)
	check(from.y - top > 25.0, "the pounce rises in an arc, peak %.0f px" % (from.y - top))
	check(from.x - wolf.position.x > 80.0, "the pounce covers ground, %.0f px" % (from.x - wolf.position.x))
	check(player.hp < player.max_hp, "the pounce hits a player in its path")
	check(wolf.state == Wolf.State.PROWL and wolf.is_on_floor(), "the wolf lands and prowls again")

	await _frames(40)
	player.hp = 1
	player.take_hit(1, player.position.x + 5.0)
	check(player.dead, "the player dies at zero health")

	print("RESULT %d/%d" % [_passed, _passed + _failed])
	get_tree().quit(1 if _failed > 0 else 0)
