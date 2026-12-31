## Drives the real game and checks movement, climbing, stealth, combat and the wolf's pounce:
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


## A quick click.
func _swing(player: Player) -> void:
	player.want_attack = true
	await _frames(45)


## Puts the player somewhere with every button released and a full stamina bar.
func _place(player: Player, at: Vector2) -> void:
	player.want_dir = 0.0
	player.want_sneak = false
	player.want_sprint = false
	player.want_block = false
	player.want_charge = false
	player.want_up = false
	player.want_down = false
	player.attacking = false
	player.state = Player.State.MOVE
	player.stamina = 1.0
	player.velocity = Vector2.ZERO
	player.position = at


## Places in the test hall: the left wall ends at x 16, the dwarf ledge is x 480 to 544 with its top at 144.
func _climbing(player: Player) -> void:
	# the ledge is three tiles up: too high to jump, near enough to catch
	_place(player, Vector2(455, 192))
	await _frames(5)
	player.want_dir = 1.0
	player.want_jump = true
	await _frames(50)
	check(player.state == Player.State.HANG, "a jump catches a ledge three tiles up")
	check(absf(player.position.y - 161.0) < 1.0, "hangs with the feet below the ledge, at y %.0f" % player.position.y)
	var before: float = player.stamina
	await _frames(30)
	check(player.stamina == before, "hanging costs no stamina, %.2f in half a second" % (before - player.stamina))
	player.want_jump = true
	await _frames(30)
	check(player.is_on_floor() and absf(player.position.y - 144.0) < 1.0, "jump pulls up, feet at y %.0f" % player.position.y)

	# walking off the edge hangs, running off it does not
	_place(player, Vector2(490, 144))
	await _frames(5)
	player.want_sneak = true
	player.want_dir = -1.0
	var lowering: int = 0
	var step: float = 0.0
	var last: float = player.position.y
	for i: int in 50:
		await get_tree().physics_frame
		lowering += int(player.state == Player.State.LOWER)
		step = maxf(step, absf(player.position.y - last))
		last = player.position.y
	check(player.state == Player.State.HANG and player.facing == 1, "sneaking over an edge hangs from it")
	check(lowering > 10 and step < 4.0, "climbs down over %d frames, largest step %.1f px" % [lowering, step])
	player.want_down = true
	await _frames(40)
	check(player.is_on_floor() and player.position.y > 190.0, "down lets go")

	# so does holding down at a full run; the ledge is one tile thick, so there is no wall to climb down
	_place(player, Vector2(500, 144))
	await _frames(5)
	player.want_down = true
	player.want_dir = -1.0
	await _frames(40)
	check(player.state == Player.State.HANG and player.facing == 1, "down and a direction drops into a hang")
	player.want_down = false
	await _frames(2)
	player.want_dir = 1.0
	player.want_down = true
	await _frames(40)
	check(player.is_on_floor() and player.position.y > 190.0, "no climbing down a one-tile ledge")
	await _edge_and_wall(player)
	_place(player, Vector2(500, 144))
	await _frames(5)
	player.want_dir = -1.0
	await _frames(20)
	check(player.state == Player.State.MOVE and player.position.x < 480.0, "running off an edge does not hang")

	# the underside of the planks at x 224 to 240 is a wall with no ledge until its top at 128
	_place(player, Vector2(248, 170))
	player.want_dir = -1.0
	await _frames(3)
	check(player.state != Player.State.HANG, "no ledge below the top of a wall")

	# the left wall goes on past what stamina allows
	_place(player, Vector2(21, 192))
	await _frames(5)
	player.want_dir = -1.0
	await _frames(10)
	check(player.state == Player.State.MOVE, "walking into a wall does not grab it")
	player.want_jump = true
	await _frames(35)
	check(player.state == Player.State.CLIMB, "jumping into a wall grabs it")
	var held: float = player.position.y
	await _frames(30)
	check(player.state == Player.State.CLIMB and player.position.y == held, "pushing into the wall stays level")
	player.want_down = true
	await _frames(15)
	check(player.state == Player.State.CLIMB and player.position.y > held + 6.0, "down climbs down, %.0f px" % (player.position.y - held))
	player.want_down = false
	player.want_dir = 0.0
	await _frames(40)
	check(player.is_on_floor(), "letting go of the direction drops off the wall")
	player.want_dir = -1.0
	await _frames(40)
	player.stamina = 1.0
	player.want_up = true
	player.want_jump = true
	var top: float = player.position.y
	var climbed: int = 0
	for i: int in 240:
		await get_tree().physics_frame
		top = minf(top, player.position.y)
		climbed += int(player.state == Player.State.CLIMB)
	var tiles: float = (192.0 - top) / 16.0
	check(climbed > 80 and climbed < 95, "a full bar climbs for about 1.5 s, was %.2f s" % (climbed / 60.0))
	check(tiles > 4.5 and tiles < 6.0, "jump and climb together reach %.1f tiles" % tiles)
	check(player.is_on_floor(), "falls when stamina runs out")
	player.want_up = false
	await _frames(70)
	check(player.stamina == 1.0, "stamina refills on the ground, %.2f" % player.stamina)

	# being hit knocks the player off the wall
	player.want_up = true
	player.want_jump = true
	await _frames(35)
	check(player.state == Player.State.CLIMB, "climbs again after resting")
	player.take_hit(1, player.position.x - 5.0)
	check(player.state == Player.State.MOVE, "a hit breaks the climb")
	player.hp = player.max_hp
	_place(player, Vector2(96, 192))
	await _frames(40)


## The wall at x 592 to 608 runs from y 112 down to 160, with a ledge on top.
func _edge_and_wall(player: Player) -> void:
	_place(player, Vector2(604, 112))
	await _frames(5)
	player.want_down = true
	player.want_dir = -1.0
	await _frames(40)
	check(player.state == Player.State.HANG and absf(player.position.y - 129.0) < 1.0, "hangs at the top of the wall")
	var before: float = player.stamina
	await _frames(60)
	var hang_cost: float = before - player.stamina
	check(player.state == Player.State.HANG, "keeps hanging while down and the direction stay held")

	player.want_dir = 1.0
	before = player.stamina
	await _frames(30)
	var climb_cost: float = (before - player.stamina) * 2.0
	check(player.state == Player.State.CLIMB and player.position.y > 141.0, "down and toward the wall climbs down, y %.0f" % player.position.y)
	check(hang_cost == 0.0 and climb_cost > 0.5, "a second of climbing costs %.2f, of hanging %.2f" % [climb_cost, hang_cost])

	player.want_down = false
	player.want_up = true
	var jolt: float = 0.0
	var last: float = player.position.y
	for i: int in 50:
		await get_tree().physics_frame
		jolt = maxf(jolt, absf(player.position.y - last))
		last = player.position.y
	check(player.state == Player.State.HANG and absf(player.position.y - 129.0) < 1.0, "climbing up ends in a hang")
	check(jolt < 2.0, "without a jolt, largest step %.1f px" % jolt)
	player.want_up = false
	await _frames(2)
	player.want_up = true
	await _frames(30)
	check(player.is_on_floor() and absf(player.position.y - 112.0) < 1.0, "pressing up again pulls up")

	# down alone lets go
	_place(player, Vector2(604, 112))
	await _frames(5)
	player.want_down = true
	player.want_dir = -1.0
	await _frames(40)  # off the edge, then the climb down
	player.want_down = false
	player.want_dir = 0.0
	await _frames(2)
	player.want_down = true
	await _frames(2)
	check(player.state == Player.State.MOVE, "down alone lets go of a wall")

	# from the floor: a jump onto the wall, then one climb to the top
	_place(player, Vector2(566, 192))
	await _frames(10)
	player.want_dir = 1.0
	player.want_up = true
	player.want_jump = true
	await _frames(130)
	check(player.state == Player.State.HANG and absf(player.position.y - 129.0) < 1.0, "a running jump and a climb reach the top, y %.0f, stamina %.2f" % [player.position.y, player.stamina])
	player.want_up = false


func _stealth(world: Node, player: Player) -> void:
	# patrols, and stays on its platform (x 592 to 704, top at 112)
	_place(player, Vector2(96, 192))
	var walker: Goblin = world.call("spawn", "goblin", Vector2(648, 112))
	var least: float = walker.position.x
	var most: float = least
	for i: int in 720:
		await get_tree().physics_frame
		least = minf(least, walker.position.x)
		most = maxf(most, walker.position.x)
	check(most - least > 60.0, "a goblin patrols, covering %.0f px" % (most - least))
	check(walker.position.y < 113.0 and walker.is_unaware(), "it turns at the ends of its platform")
	walker.queue_free()

	# behind its back: sneaking is silent
	var guard: Goblin = world.call("spawn", "goblin", Vector2(400, 192))
	guard.patrols = false
	guard.face(1)
	_place(player, Vector2(340, 192))
	await _frames(5)
	player.want_sneak = true
	player.want_dir = 1.0
	await _frames(65)
	player.want_dir = 0.0
	check(guard.is_unaware(), "sneaking up from behind is not noticed")
	await _swing(player)
	check(not is_instance_valid(guard) or guard.dead, "a sneak attack kills a goblin in one hit")

	# sprinting is heard from farther than walking, then seen when it turns around
	guard = world.call("spawn", "goblin", Vector2(400, 192))
	guard.patrols = false
	guard.face(1)
	_place(player, Vector2(330, 192))
	await _frames(5)
	player.want_dir = 1.0
	await _frames(3)
	player.want_dir = 0.0
	check(guard.is_unaware(), "walking 70 px behind a goblin is not heard")
	_place(player, Vector2(330, 192))
	await _frames(5)
	player.want_sprint = true
	player.want_dir = 1.0
	await _frames(3)
	player.want_sprint = false
	player.want_dir = 0.0
	check(guard.awareness == Enemy.Awareness.SUSPICIOUS, "sprinting there makes it suspicious")
	await _frames(40)
	check(guard.awareness == Enemy.Awareness.ALERT, "it turns around and sees the player")

	# out of sight it searches, then gives up
	_place(player, Vector2(96, 192))
	await _frames(45)
	check(guard.awareness == Enemy.Awareness.SUSPICIOUS, "losing sight drops it back to suspicious")
	await _frames(500)
	check(guard.is_unaware(), "then it calms down")
	guard.queue_free()

	# walls block sight: the player is on the far side of the hanging planks (x 224 to 240, y 128 to 160)
	guard = world.call("spawn", "goblin", Vector2(270, 192))
	guard.ai_on = false
	guard.face(-1)
	_place(player, Vector2(200, 192))
	await _frames(3)
	check(guard.can_see(), "a goblin sees along open ground")
	guard.position = Vector2(270, 158)
	player.position = Vector2(200, 158)
	check(not guard.can_see(), "but not through a wall")
	guard.queue_free()
	await _frames(5)


## A goblin in reach that has seen the player and swings as soon as it may.
func _attacker(world: Node, player: Player, side: float = 1.0) -> Goblin:
	_place(player, Vector2(300, 192))
	player.hp = player.max_hp
	player.face(int(side))
	var goblin: Goblin = world.call("spawn", "goblin", Vector2(300 + 20 * side, 192))
	goblin.awareness = Enemy.Awareness.ALERT
	return goblin


## Waits for the goblin's swing to begin, then `delay` more frames, and swings.
func _answer(player: Player, goblin: Goblin, delay: int) -> void:
	for i: int in 120:
		if goblin.attacking:
			break
		await get_tree().physics_frame
	await _frames(delay)
	player.want_attack = true
	await _frames(30)


## Sprinting is faster, carries through a jump, and gives way to everything slower.
func _sprinting(player: Player) -> void:
	var gone: Array[float] = []
	for fast: bool in [false, true]:
		_place(player, Vector2(260, 192))
		await _frames(30)
		player.want_sprint = fast
		player.want_dir = 1.0
		await _frames(5)
		player.want_jump = true
		var from: float = player.position.x
		await _frames(35)
		gone.append(player.position.x - from)
		check(not player.is_on_floor() and player.sprinting == fast, "in the air, sprinting is %s" % player.sprinting)
		await _frames(20)
	check(gone[1] > gone[0] * 1.4, "a sprinting jump goes farther: %.0f against %.0f px" % [gone[1], gone[0]])
	check(player.sprinting and player.sprite.animation == &"sprint", "still sprinting after it lands")
	player.want_sneak = true
	await _frames(3)
	check(player.sneaking and not player.sprinting and player.velocity.x == Player.SNEAK_SPEED, "sneaking wins over sprinting")
	player.want_sneak = false
	_place(player, Vector2(260, 192))
	await _frames(20)
	player.want_jump = true
	await _frames(8)
	player.want_sprint = true
	player.want_dir = 1.0
	await _frames(5)
	check(player.velocity.x == Player.SPEED, "a sprint can't start in the air")
	for action: String in ["sprint", "sneak"]:
		var key: InputEventKey = InputMap.action_get_events(action)[0]
		check(key.physical_keycode == (KEY_SHIFT if action == "sprint" else KEY_CTRL), "%s is on %s" % [action, key.as_text()])
	_place(player, Vector2(300, 192))
	await _frames(40)


func _dashing(player: Player) -> void:
	_place(player, Vector2(300, 192))
	await _frames(40)
	player.want_dir = -1.0
	player.want_dash = true
	await _frames(1)
	player.want_dir = 0.0
	await _frames(20)
	var gone: float = 300.0 - player.position.x
	check(gone > 34.0 and gone < 50.0, "a dash covers about 2.5 tiles, was %.0f px" % gone)
	check(player.state == Player.State.MOVE and player.stamina == 1.0, "a dash ends by itself and uses no stamina")
	var from: float = player.position.x
	player.want_dash = true
	await _frames(5)
	check(player.position.x == from, "no second dash straight after the first")
	await _frames(40)
	player.want_dash = true
	await _frames(4)
	check(player.state == Player.State.DASH, "dashes again after a rest")
	check(player.take_hit(1, player.position.x + 5.0) and player.hp == player.max_hp - 1, "a dash gives no protection")
	check(player.state == Player.State.MOVE, "a hit ends the dash")
	player.hp = player.max_hp
	await _frames(60)
	player.want_jump = true
	await _frames(12)
	player.want_dir = 1.0
	player.want_dash = true
	await _frames(1)
	var height: float = player.position.y
	from = player.position.x
	await _frames(9)
	check(player.state == Player.State.DASH and absf(player.position.y - height) < 0.5, "a jump can dash, and flies level")
	await _frames(4)
	player.want_dir = 0.0
	check(player.position.x - from > 34.0, "an air dash covers as much as one on the ground, %.0f px" % (player.position.x - from))
	player.set("_dash_rest", 0.0)
	player.want_dash = true
	await _frames(2)
	check(player.state == Player.State.MOVE, "only one dash per jump")
	await _frames(60)


## Out of a ledge hang (480 to 544, top at 144) and off the left wall (x 16).
func _leaping(player: Player) -> void:
	for move: String in ["jump", "dash"]:
		_place(player, Vector2(490, 144))
		await _frames(35)
		player.want_sneak = true
		player.want_dir = -1.0
		await _frames(50)
		check(player.state == Player.State.HANG, "hangs before the %s" % move)
		player.want_sneak = false
		var hung: Vector2 = player.position
		player.want_jump = move == "jump"
		player.want_dash = move == "dash"
		await _frames(12)
		check(hung.x - player.position.x > 12.0 and player.state != Player.State.PULL_UP, "a %s leaves the ledge, %.0f px" % [move, hung.x - player.position.x])
		if move == "jump":
			check(hung.y - player.position.y > 20.0, "and rises, %.0f px" % (hung.y - player.position.y))
		await _frames(60)

	for move: String in ["jump", "dash", "late jump"]:
		await _onto_wall(player)
		var held: Vector2 = player.position
		var left: float = player.stamina
		if move == "late jump":
			player.want_dir = 1.0
			await _frames(3)
		player.want_jump = move != "dash"
		player.want_dash = move == "dash"
		await _frames(8)
		check(player.position.x - held.x > 7.0 and player.facing == 1, "a %s leaves the wall, %.0f px" % [move, player.position.x - held.x])
		if move != "dash":
			check(player.position.y < held.y - 10.0 and left - player.stamina > 0.35, "it rises and costs stamina, %.0f px" % (held.y - player.position.y))
		_place(player, Vector2(60, 192))
		await _frames(40)

	# W is jump and climb at once: pressed on the wall it climbs
	await _onto_wall(player)
	player.want_up = false
	await _frames(3)
	player.want_up = true
	player.want_jump = true
	await _frames(3)
	check(player.state == Player.State.CLIMB, "pressing W on a wall climbs, it does not jump off")

	# jumping off and back on must not get past what stamina allows
	_place(player, Vector2(21, 192))
	await _frames(5)
	player.want_dir = -1.0
	player.want_up = true
	player.want_jump = true
	var top: float = 192.0
	for i: int in 400:
		await get_tree().physics_frame
		if player.state == Player.State.CLIMB:
			player.want_jump = true
		top = minf(top, player.position.y)
	check((192.0 - top) / 16.0 < 7.0, "wall jumps alone reach %.1f tiles" % ((192.0 - top) / 16.0))
	_place(player, Vector2(96, 192))
	await _frames(40)


## Every action carries its own distance.
func _noises(world: Node, player: Player) -> void:
	var heard: Array[float] = []
	var listen: Callable = func(_at: Vector2, radius: float) -> void: heard.append(radius)
	_place(player, Vector2(300, 192))
	player.face(1)
	await _frames(60)
	player.noise.connect(listen)
	player.want_sneak = true
	player.want_dir = 1.0
	await _frames(40)
	check(heard.is_empty(), "sneaking is silent, heard %s" % [heard])
	player.want_sneak = false
	await _frames(30)
	check(heard.size() >= 2 and heard.count(Player.WALK_NOISE) == heard.size(), "walking steps are quiet, %s" % [heard])
	heard.clear()
	player.want_sprint = true
	await _frames(30)
	check(heard.count(Player.SPRINT_NOISE) >= 2 and heard.count(Player.SPRINT_NOISE) == heard.size(), "sprinting steps are loud, %s" % [heard])
	player.want_sprint = false
	player.want_dir = 0.0
	await _frames(3)
	heard.clear()
	player.want_attack = true
	player.want_charge = true
	await _frames(30)
	player.want_dir = 1.0
	await _frames(60)
	check(player.is_fully_charged() and heard.is_empty(), "charging is silent, also on the move, %s" % [heard])
	player.want_dir = 0.0
	player.want_charge = false
	await _frames(45)
	check(heard == [Player.SWING_NOISE], "a charged miss is as loud as any swing, %s" % [heard])
	heard.clear()
	player.want_jump = true
	await _frames(60)
	check(heard == [Player.JUMP_NOISE, Player.LAND_NOISE], "a jump and its landing, %s" % [heard])
	heard.clear()
	await _swing(player)
	check(heard == [Player.SWING_NOISE], "a miss, %s" % [heard])
	heard.clear()
	player.want_dash = true
	await _frames(40)
	check(heard == [Player.DASH_NOISE], "a dash, %s" % [heard])
	heard.clear()
	var goblin: Goblin = world.call("spawn", "goblin", player.position + Vector2(20, 0))
	goblin.ai_on = false
	goblin.awareness = Enemy.Awareness.ALERT
	await _frames(5)
	await _swing(player)
	check(heard == [Player.HIT_NOISE], "a hit is louder than a miss, %s" % [heard])
	goblin.queue_free()
	heard.clear()
	player.want_block = true
	await _frames(20)
	player.take_hit(1, player.position.x + 10.0)
	player.stamina = 0.0
	player.take_hit(1, player.position.x + 10.0)
	check(heard == [Player.BLOCK_NOISE, Player.BREAK_NOISE], "a block, and a louder broken one, %s" % [heard])
	player.want_block = false
	await _frames(100)
	heard.clear()
	await _onto_wall(player)
	await _frames(15)
	check(heard.count(Player.CLIMB_NOISE) >= 2, "climbing makes small noises, %s" % [heard])
	_place(player, Vector2(500, 144))
	await _frames(20)
	heard.clear()
	player.want_down = true
	player.want_dir = -1.0
	await _frames(60)
	heard = heard.filter(func(radius: float) -> bool: return radius != Player.WALK_NOISE)  # the way to the edge
	check(player.state == Player.State.HANG and heard.is_empty(), "catching a ledge and hanging are silent, %s" % [heard])
	player.noise.disconnect(listen)
	_place(player, Vector2(96, 192))
	await _frames(40)


func _onto_wall(player: Player) -> void:
	_place(player, Vector2(21, 192))
	await _frames(5)
	player.want_dir = -1.0
	player.want_up = true
	player.want_jump = true
	await _frames(35)
	check(player.state == Player.State.CLIMB, "is on the wall")


## The forgiving side of walls: presses a little early or late, and without holding on first.
func _easy_walls(player: Player) -> void:
	for late: int in [12, 40]:
		await _onto_wall(player)
		player.want_up = false
		player.want_dir = 0.0
		var y: float = player.position.y
		await _frames(late)
		player.want_jump = true
		await _frames(4)
		var kicked: bool = player.velocity.x > 60.0 and player.velocity.y < 0.0
		check(kicked == (late == 12), "a jump %d frames after letting go %s the wall, dropped %.0f px" % [late, "kicks off" if late == 12 else "is too late for", player.position.y - y])
		await _frames(60)

	await _onto_wall(player)
	player.want_dir = 0.0
	await _frames(5)
	check(player.state == Player.State.CLIMB, "a short break in the push does not lose the wall")
	player.want_up = false
	player.want_dir = 1.0
	await _frames(2)
	player.want_up = true
	player.want_jump = true
	await _frames(4)
	check(player.velocity.x > 60.0 and player.velocity.y < 0.0, "W while pushing away jumps off")

	_place(player, Vector2(24, 192))
	await _frames(40)
	player.want_jump = true
	await _frames(12)
	player.want_jump = true
	await _frames(4)
	check(player.velocity.x > 60.0 and player.stamina < 0.65, "a second jump kicks off a wall never grabbed")
	await _frames(60)

	_place(player, Vector2(24, 192))
	await _frames(40)
	player.want_jump = true
	await _frames(36)
	check(not player.is_on_floor(), "is about to land, %.0f px up" % (192.0 - player.position.y))
	player.want_jump = true
	await _frames(10)
	check(player.velocity.y < 0.0 and player.velocity.x == 0.0 and player.stamina == 1.0, "a jump pressed just before landing beside a wall is an ordinary jump")
	await _frames(60)


func _charging(world: Node, player: Player) -> void:
	# frames held, damage to an alert enemy, damage to an unaware one
	for step: Array in [[3, 1, 3], [25, 1, 3], [45, 2, 5], [90, 5, 10]]:
		for unaware: bool in [false, true]:
			_place(player, Vector2(300, 192))
			await _frames(40)
			var wolf: Wolf = world.call("spawn", "wolf", Vector2(322, 192))
			wolf.ai_on = false
			wolf.max_hp = 50
			wolf.hp = 50
			wolf.awareness = Enemy.Awareness.CALM if unaware else Enemy.Awareness.ALERT
			player.face(1)
			player.want_attack = true
			player.want_charge = true
			var held: int = step[0]
			await _frames(held)
			check(player.charging == (held > 20), "held %d frames, charging is %s" % [held, player.charging])
			check(player.is_fully_charged() == (held == 90), "held %d frames, full is %s" % [held, player.is_fully_charged()])
			check(wolf.hp == 50, "nothing is hit while charging")
			player.want_charge = false
			await _frames(45)
			var expected: int = step[2] if unaware else step[1]
			check(50 - wolf.hp == expected, "held %d frames does %d damage, expected %d" % [held, 50 - wolf.hp, expected])
			check(not player.attacking, "the swing is over")
			wolf.queue_free()

	for stop: String in ["hit", "block", "dash"]:
		_place(player, Vector2(300, 192))
		player.hp = player.max_hp
		await _frames(50)
		player.want_attack = true
		player.want_charge = true
		await _frames(70)
		check(player.is_fully_charged(), "is charged before the %s" % stop)
		if stop == "hit":
			player.take_hit(1, 310.0)
		player.want_block = stop == "block"
		player.want_dash = stop == "dash"
		await _frames(2)
		check(not player.charging and not player.attacking, "a %s ends the charge" % stop)
		await _frames(30)
		check(not player.charging, "and it does not start again by itself")
	player.want_block = false
	player.want_charge = false
	player.hp = player.max_hp
	_place(player, Vector2(96, 192))
	await _frames(40)


func _slamming(world: Node, player: Player) -> void:
	var heard: Array[float] = []
	var listen: Callable = func(_at: Vector2, radius: float) -> void: heard.append(radius)
	player.noise.connect(listen)
	for unaware: bool in [true, false]:
		_place(player, Vector2(300, 192))
		await _frames(50)
		var wolf: Wolf = world.call("spawn", "wolf", Vector2(312, 192))
		wolf.ai_on = false
		wolf.awareness = Enemy.Awareness.CALM if unaware else Enemy.Awareness.ALERT
		player.want_jump = true
		await _frames(18)
		heard.clear()
		player.want_down = true
		player.want_attack = true
		await _frames(2)
		check(player.state == Player.State.SLAM and player.velocity.y > 300.0, "down and attack in the air slams")
		await _frames(12)
		if unaware:
			check(not is_instance_valid(wolf) or wolf.dead, "a slam kills an unaware wolf")
		else:
			check(wolf.hp == 1, "a slam takes two health from an aware wolf, it has %d" % wolf.hp)
		check(heard == [Player.SLAM_NOISE], "the landing makes one loud noise, %s" % [heard])
		check(player.state == Player.State.SLAM, "and holds the player a moment")
		await _frames(20)
		check(player.state == Player.State.MOVE, "then lets go")
		if is_instance_valid(wolf):
			wolf.queue_free()
	player.noise.disconnect(listen)
	_place(player, Vector2(300, 192))
	await _frames(20)
	player.want_down = true
	await _swing(player)
	check(player.state == Player.State.MOVE, "no slam from the ground")
	player.want_down = false


func _blocking(world: Node, player: Player) -> void:
	_place(player, Vector2(300, 192))
	player.hp = player.max_hp
	player.face(1)
	await _frames(40)
	player.want_jump = true
	await _frames(3)
	check(player.stamina == 1.0, "a jump spends no stamina, %.2f left" % player.stamina)
	await _frames(60)
	player.stamina = 0.0
	player.want_jump = true
	await _frames(1)
	check(not player.is_on_floor(), "jumps on an empty bar")
	await _frames(120)

	player.want_block = true
	player.want_dir = -1.0
	await _frames(30)
	var walked: float = 300.0 - player.position.x
	check(walked > 9.0 and walked < 14.0 and player.facing == 1, "blocking backs away slowly, %.0f px in half a second" % walked)
	player.want_dir = 0.0
	check(player.take_hit(1, player.position.x + 10.0) and player.hp == player.max_hp, "a block stops the hit")
	check(absf(player.stamina - 0.65) < 0.01, "and costs stamina, %.2f left" % player.stamina)
	await _frames(20)
	check(absf(player.stamina - 0.65) < 0.01, "stamina does not come back behind a block")
	player.stamina = 0.2
	player.take_hit(1, player.position.x + 10.0)
	check(player.state == Player.State.STAGGERED and player.hp == player.max_hp, "blocking a little short of stamina staggers")
	player.want_attack = true
	await _frames(5)
	check(not player.attacking, "no attacking while staggered")
	await _frames(45)
	check(player.state == Player.State.MOVE and player.blocking, "the stagger passes")
	player.take_hit(1, player.position.x - 10.0)
	check(player.hp == player.max_hp - 1, "a block does not cover the back")

	# with nothing left to pay for the hit it goes further: flat on the ground, open to hits
	_place(player, Vector2(300, 192))
	player.hp = player.max_hp
	player.face(1)
	player.want_block = true
	await _frames(40)
	player.stamina = 0.0
	player.take_hit(1, player.position.x + 10.0)
	check(player.state == Player.State.COLLAPSED and player.hp == player.max_hp, "blocking on an empty bar collapses")
	check(player.take_hit(1, player.position.x + 10.0) and player.hp == player.max_hp - 1, "a collapsed player can be hurt")
	await _frames(50)
	var lying: float = player.position.x
	player.want_dir = 1.0
	player.want_dash = true
	await _frames(10)
	check(player.state == Player.State.COLLAPSED and player.position.x == lying, "it lasts through a hit, and nothing moves the player")
	player.want_dir = 0.0
	await _frames(25)
	check(player.state == Player.State.MOVE and player.sprite.rotation == 0.0, "then the player stands up")
	_place(player, Vector2(300, 192))
	await _frames(5)
	player.stamina = 0.5
	player.want_block = true
	await _frames(10)
	player.take_hit(3, player.position.x + 10.0)
	check(player.state == Player.State.COLLAPSED, "a heavy hit collapses with half a bar left")
	await _frames(90)

	# perfect: raised within the last few frames
	_place(player, Vector2(300, 192))
	player.hp = player.max_hp
	player.face(1)
	await _frames(40)
	player.stamina = 0.0
	player.want_block = true
	await _frames(3)
	player.take_hit(1, player.position.x + 10.0)
	check(player.state == Player.State.MOVE and player.hp == player.max_hp, "a perfect block needs no stamina")
	player.stamina = 1.0
	await _frames(10)
	player.want_block = false
	await _frames(3)
	player.want_block = true
	await _frames(3)
	player.take_hit(1, player.position.x + 10.0)
	check(player.stamina < 0.7, "tapping block over and over is never perfect")

	# a perfect block throws the attacker back as far as a parry, but it recovers sooner
	var pushed: Array[float] = []
	for perfect: bool in [true, false]:
		var foe: Goblin = _attacker(world, player)
		if perfect:
			while foe.strike_in() > 0.05:
				await get_tree().physics_frame
			player.want_block = true
		else:
			await _answer(player, foe, 0)
		for i: int in 30:
			if foe.is_stunned():
				break
			await get_tree().physics_frame
		check(foe.is_stunned() and player.hp == player.max_hp and player.stamina == 1.0, "a perfect block or parry stops a goblin, perfect %s" % perfect)
		await _frames(15 if perfect else 1)
		pushed.append(foe.position.x - player.position.x)
		await _frames(8)
		if perfect:
			check(not foe.is_stunned() and foe.hp == 2, "after a perfect block it is soon back")
		foe.queue_free()
		player.want_block = false
		await _frames(30)
	check(pushed[0] > 25.0 and absf(pushed[0] - pushed[1]) < 3.0, "both push equally far, to %s px" % [pushed])

	_place(player, Vector2(300, 192))
	player.face(1)
	var leaper: Wolf = world.call("spawn", "wolf", Vector2(410, 192))
	leaper.ai_on = false
	await _frames(20)
	leaper.face(-1)
	leaper.start_attack("pounce", 110.0)
	while leaper.position.x - player.position.x > 52.0 and leaper.state == Wolf.State.ATTACK:
		await get_tree().physics_frame
	var met: float = leaper.position.x
	player.want_block = true
	for i: int in 25:
		await get_tree().physics_frame
		met = minf(met, leaper.position.x)
	check(player.hp == player.max_hp and leaper.state == Wolf.State.PROWL and leaper.position.x > met + 5.0, "a perfect block throws back a pouncing wolf, %.0f px" % (leaper.position.x - met))
	leaper.queue_free()
	player.want_block = false
	await _frames(20)

	# and against a real swing
	var goblin: Goblin = _attacker(world, player)
	player.want_block = true
	await _frames(70)
	check(player.hp == player.max_hp and absf(player.stamina - 0.65) < 0.01, "one goblin swing costs one block, %.2f left" % player.stamina)
	goblin.queue_free()
	player.want_block = false
	await _frames(5)


func _parrying(world: Node, player: Player) -> void:
	for side: float in [1.0, -1.0]:
		var goblin: Goblin = _attacker(world, player, side)
		await _answer(player, goblin, 0)
		check(player.hp == player.max_hp and goblin.hp == 2 and goblin.is_stunned(), "swinging together parries, side %.0f" % side)
		await _frames(10)
		await _swing(player)
		check(goblin.hp == 1, "a parried goblin is open to a hit")
		goblin.queue_free()
		await _frames(5)

	# a parry can be cut short with a dash, even right after another dash; a plain swing can't
	var open: Goblin = _attacker(world, player)
	for i: int in 120:
		if open.attacking:
			break
		await get_tree().physics_frame
	player.want_attack = true
	for i: int in 30:
		await get_tree().physics_frame
		if open.is_stunned():
			break
	player.set("_dash_rest", 0.5)
	player.want_dir = -1.0
	player.want_dash = true
	await _frames(2)
	check(open.is_stunned() and player.state == Player.State.DASH and not player.attacking, "a dash cuts a parry short")
	open.queue_free()
	player.want_dir = 0.0
	await _frames(60)
	player.want_attack = true
	await _frames(3)
	player.want_dash = true
	await _frames(2)
	check(player.state == Player.State.MOVE and player.attacking, "but not a plain swing")
	await _frames(45)

	var late: Goblin = _attacker(world, player)
	await _answer(player, late, 10)
	check(player.hp == player.max_hp - 1 and not late.is_stunned(), "swinging too late is no parry")
	late.queue_free()
	await _frames(40)

	var away: Goblin = _attacker(world, player)
	player.face(-1)
	await _answer(player, away, 0)
	check(player.hp == player.max_hp - 1 and not away.is_stunned(), "no parry with your back turned")
	away.queue_free()
	await _frames(40)

	_place(player, Vector2(300, 192))
	player.hp = player.max_hp
	player.face(1)
	var wolf: Wolf = world.call("spawn", "wolf", Vector2(410, 192))
	wolf.ai_on = false
	await _frames(20)
	wolf.face(-1)
	wolf.start_attack("pounce", 110.0)
	while wolf.position.x - player.position.x > 78.0 and wolf.state == Wolf.State.ATTACK:
		await get_tree().physics_frame
	player.want_attack = true
	await _frames(30)
	check(player.hp == player.max_hp and wolf.hp == 3 and wolf.is_stunned(), "a pounce can be parried in the air")
	wolf.queue_free()
	await _frames(40)


## Bodies block: walking, dashing and pouncing all stop at the other one.
func _bodies(world: Node, player: Player) -> void:
	for kind: String in ["goblin", "wolf"]:
		_place(player, Vector2(330, 192))
		var enemy: Enemy = world.call("spawn", kind, Vector2(390, 192))
		enemy.ai_on = false
		await _frames(10)
		var apart: float = (player.body_size.x + enemy.body_size.x) / 2.0 - 0.5  # a wolf's muzzle adds to it
		var stood: float = enemy.position.x
		var least: float = 999.0
		player.want_dir = 1.0
		for i: int in 90:
			await get_tree().physics_frame
			least = minf(least, enemy.position.x - player.position.x)
		player.want_dir = 0.0
		check(least >= apart and absf(enemy.position.x - stood) < 2.0, "walking into a %s stops, gap %.1f" % [kind, least])
		player.want_dash = true
		for i: int in 30:
			await get_tree().physics_frame
			least = minf(least, enemy.position.x - player.position.x)
		check(least >= apart, "a dash does not pass through a %s, gap %.1f" % [kind, least])
		# dropped on its head: slides off to one side
		_place(player, enemy.position + Vector2(1, -40))
		await _frames(60)
		check(player.is_on_floor() and absf(enemy.position.x - player.position.x) >= apart, "landing on a %s slides off" % kind)
		enemy.queue_free()
		await _frames(3)

	await _wolf_attacks(world, player)


## Neither attack ends inside the player, whatever they do, and each one has a wind-up and a follow-through that can't hurt.
func _wolf_attacks(world: Node, player: Player) -> void:
	for kind: String in ["bite", "pounce"]:
		_place(player, Vector2(300, 192))
		player.face(1)
		player.hp = player.max_hp
		var distance: float = 52.0 if kind == "bite" else 100.0
		var wolf: Wolf = world.call("spawn", "wolf", Vector2(300 + distance, 192))
		wolf.ai_on = false
		await _frames(30)
		wolf.face(-1)
		wolf.start_attack(kind, distance)
		var hit_at: int = -1
		var last: int = 0
		for i: int in 100:
			await get_tree().physics_frame
			if wolf.state != Wolf.State.ATTACK:
				break
			last = i
			if hit_at < 0 and player.hp < player.max_hp:
				hit_at = i
		check(hit_at > 18 and last - hit_at > 18, "a %s winds up for %d ticks and recovers for %d" % [kind, hit_at, last - hit_at])
		check(player.hp == player.max_hp - 1, "a %s does one damage" % kind)
		wolf.queue_free()
		await _frames(40)

	_place(player, Vector2(300, 192))
	player.hp = player.max_hp
	var short: Wolf = world.call("spawn", "wolf", Vector2(370, 192))
	short.ai_on = false
	await _frames(30)
	short.face(-1)
	short.start_attack("bite", 56.0)
	await _frames(60)
	check(player.hp == player.max_hp, "a bite misses a player out of reach")
	short.queue_free()

	for what: String in ["stands", "walks in", "walks away", "jumps in", "blocks", "is untouchable"]:
		var deepest: float = 0.0
		var longest: int = 0
		var nearest: float = 999.0
		for distance: float in [52.0, 68.0, 85.0, 110.0, 135.0, 158.0]:
			_place(player, Vector2(300, 192))
			player.face(1)
			player.hp = player.max_hp
			var wolf: Wolf = world.call("spawn", "wolf", Vector2(300 + distance, 192))
			wolf.ai_on = false
			await _frames(30)
			wolf.face(-1)
			wolf.start_attack("bite" if distance < Wolf.BITE_FROM else "pounce", distance)
			var inside: int = 0
			for i: int in 90:
				if what == "is untouchable":
					player.set("_hurt_left", 0.2)
				elif what == "blocks":
					player.want_block = true
				elif i == 20 and what != "stands":
					player.want_dir = -1.0 if what == "walks away" else 1.0
				if i == 36 and what == "jumps in":
					player.want_jump = true
				await get_tree().physics_frame
				var over: Rect2 = wolf.pushbox().intersection(player.hurtbox())
				if minf(over.size.x, over.size.y) > 1.0:
					inside += 1
					longest = maxi(longest, inside)
					deepest = maxf(deepest, over.size.x)
				else:
					inside = 0
			player.want_dir = 0.0
			player.want_block = false
			nearest = minf(nearest, absf(wolf.position.x - player.position.x))
			wolf.queue_free()
			await _frames(3)
		check(longest <= 3, "a wolf's attack stays out of a player who %s: %d ticks inside, %.0f px deep" % [what, longest, deepest])
		if what in ["stands", "blocks"]:  # 13 px of shield and 29 px of head, as drawn
			check(nearest >= 42.0, "and leaves room for its head and their shield when a player %s: %.0f px" % [what, nearest])
	player.set("_hurt_left", 0.0)
	player.hp = player.max_hp
	await _frames(30)


## Sight is a cone from the eyes; hearing is a circle.
func _cone(world: Node, player: Player) -> void:
	_place(player, Vector2(96, 192))
	var guard: Goblin = world.call("spawn", "goblin", Vector2(400, 192))
	guard.ai_on = false
	guard.face(1)
	await _frames(3)
	check(guard.in_view(Vector2(480, 192)), "sees straight ahead")
	check(not guard.in_view(Vector2(440, 140)), "not far above the cone")
	check(not guard.in_view(Vector2(360, 192)), "not behind")
	guard.awareness = Enemy.Awareness.ALERT
	check(guard.in_view(Vector2(440, 140)) and not guard.in_view(Vector2(360, 192)), "an alert cone is wider, still not behind")
	guard.queue_free()
	await _frames(3)


## A sleeper sees nothing, hears only loud noise close by, and wakes to that or to a hit.
func _sleeping(world: Node, player: Player) -> void:
	_place(player, Vector2(300, 192))
	await _frames(5)
	var goblin: Goblin = world.call("spawn", "goblin", Vector2(340, 192))
	goblin.face(-1)
	goblin.sleep(60.0)
	await _frames(30)
	check(goblin.asleep and goblin.is_unaware() and not goblin.can_see(), "a sleeper does not see a player in front of it")
	check(SensesView.outline(goblin).is_empty(), "the senses view draws it no sight")
	goblin.hear(goblin.position + Vector2(10, 0), Player.CLIMB_NOISE)
	check(goblin.asleep, "a quiet noise does not wake it, however close")
	goblin.hear(goblin.position + Vector2(10, 0), Player.WALK_NOISE)
	check(goblin.asleep, "nor does a walking step")
	goblin.hear(goblin.position + Vector2(60, 0), Player.SPRINT_NOISE)
	check(goblin.asleep, "a sprinting step 60 px off does not wake it")
	goblin.ai_on = false
	goblin.ai_on = true
	goblin.hear(goblin.position + Vector2(30, 0), Player.SPRINT_NOISE)
	check(not goblin.asleep and goblin.awareness == Enemy.Awareness.SUSPICIOUS, "a sprinting step close by wakes it")
	goblin.sleep(0.1)
	await _frames(12)
	check(not goblin.asleep, "it wakes by itself in the end")
	goblin.sleep(60.0)
	goblin.take_hit(1, goblin.position.x - 10.0)
	check(not goblin.asleep and goblin.awareness == Enemy.Awareness.ALERT, "a hit wakes it at once")
	goblin.queue_free()
	var sleeper: Goblin = world.call("spawn", "goblin", player.position + Vector2(20, 0))
	sleeper.sleep(60.0)
	await _frames(5)
	player.face(1)
	await _swing(player)
	check(not is_instance_valid(sleeper) or sleeper.dead, "one swing kills a sleeping goblin")


## The F3 view has to agree with what enemies really hear and see.
func _senses_view(world: Node, player: Player) -> void:
	var view: SensesView = world.find_children("*", "SensesView", true, false)[0]
	check(not view.visible, "the senses view starts hidden")
	var press := InputEventKey.new()
	press.physical_keycode = SensesView.KEY
	press.pressed = true
	Input.parse_input_event(press)
	await _frames(3)
	check(view.visible, "F3 shows the senses view")

	_place(player, Vector2(300, 192))
	await _frames(70)
	check(view.rings.is_empty(), "standing still makes no rings, there are %d" % view.rings.size())
	player.want_dir = 1.0
	await _frames(3)
	player.want_dir = 0.0
	check(view.rings.size() == 1 and view.rings[0]["radius"] == Player.WALK_NOISE, "a walking step makes one ring")

	# every spot around a guard: inside the drawn area exactly when the guard sees a player there
	var guard: Goblin = world.call("spawn", "goblin", Vector2(270, 192))
	guard.ai_on = false
	guard.face(-1)
	await _frames(3)
	for mood: Enemy.Awareness in [Enemy.Awareness.CALM, Enemy.Awareness.ALERT]:
		guard.awareness = mood
		var area: PackedVector2Array = [guard.eyes()]
		area.append_array(SensesView.outline(guard))
		var wrong: int = 0
		var seen: int = 0
		for x: int in range(80, 460, 5):
			for y: int in range(40, 192, 5):
				player.position = Vector2(x + 0.5, y + 0.5)  # off the tile edges, where a wall ray could go either way
				var sees: bool = guard.can_see()
				seen += int(sees)
				wrong += int(sees != Geometry2D.is_point_in_polygon(player.position + Enemy.CHEST, area))
		check(seen > 20 and wrong <= seen / 20, "the drawn area matches %d seen spots, %d differ" % [seen, wrong])
	guard.queue_free()
	Input.parse_input_event(press)
	await _frames(3)
	check(not view.visible, "F3 hides it again")

	var hud: Hud = world.find_children("*", "Hud", true, false)[0]
	hud.senses_button.pressed.emit()
	check(view.visible, "the on-screen button shows it")
	hud.senses_button.pressed.emit()
	press.physical_keycode = SensesView.EASY_KEY
	Input.parse_input_event(press)
	await _frames(3)
	check(view.visible, "V shows it too")
	view.toggle()

	var audio: GameAudio = world.find_children("*", "GameAudio", true, false)[0]
	audio.played.clear()
	_place(player, Vector2(300, 192))
	await _frames(20)
	player.want_dir = 1.0
	await _frames(3)
	player.want_dir = 0.0
	check("walk" in audio.played, "a walking step is heard, played %s" % [audio.played])


## The village is only built here, not played: this scene stays in the hall.
func _village(world: Node, player: Player) -> void:
	var village := Level.new()
	village.load_level(Game.LEVELS % Game.START)
	var gate: Dictionary = village.doors[0]
	var middle := Vector2(gate["at"][0], gate["at"][1])
	check(gate["to"] == "test_hall" and gate["auto"], "walking up to the castle gate leads to the hall")
	check(village.door_near(middle + Vector2(4, 0), 5.0) == gate, "the gate is found from beside its middle")
	check(village.door_near(middle - Vector2(30, 0), 14.0).is_empty(), "and not from 30 px away")
	check(village.door_near(middle - Vector2(0, 40), 14.0).is_empty(), "nor from the air above it")
	check(village.scenery.find_children("*", "Parallax2D", true, false).size() >= 10, "the village has its parallax layers")
	village.scenery.set_hour(0.0)
	var dusk: float = village.scenery._ambient.color.get_luminance()
	village.scenery.set_hour(2.0)
	check(village.scenery._ambient.color.get_luminance() < dusk, "it is darker at the gate than at the start")
	village.free()

	var wall: Array[Rect2i] = Level.blocks(["..##.", "..##.", "WWWW|"])
	check(wall == [Rect2i(2, 0, 2, 2), Rect2i(0, 2, 4, 1)], "tiles merge into few light blockers, got %s" % [wall])
	for sheet: String in ["warrior", "goblin", "wolf"]:
		var info: Dictionary = Game.sheets[sheet]
		check(LitArt.texture(info["file"]) is CanvasTexture, "%s has a normal map of the right size (tools/normal_maps.py)" % sheet)
	check(player.find_children("*", "BodyShadow", true, false).size() == 1, "the player has a shadow")


## E at the castle door goes back to the village, and coming from there you step out of that door.
func _doors(world: Node, player: Player) -> void:
	var doors: Doors = world.get("doors")
	var went: Array[String] = []
	doors.went_through.connect(func(to: String) -> void: went.append(to))
	_place(player, Vector2(100, 192))
	await _frames(20)
	doors.want_use = true
	await _frames(3)
	check(not doors.busy, "E away from the door does nothing")
	_place(player, Vector2(50, 192))
	await _frames(20)
	check(not doors.busy, "the castle door does not take you by itself")
	doors.want_use = true
	await _frames(90)
	check(went == ["village"], "E at the castle door leads to the village, went %s" % [went])
	check(absf(player.position.x - 40.0) < 1.0, "the player stands in the middle of the door, x %.0f" % player.position.x)
	check(player.modulate.a == 0.0, "and is gone from sight")
	doors.arrive("village")
	doors.curtain.modulate.a = 0.0
	await _frames(40)
	check(not doors.busy and player.is_physics_processing(), "after stepping out the player can move again")
	check(player.modulate == Color.WHITE and player.sprite.position.y == 0.0, "and looks normal again")
	player.want_dir = 1.0
	await _frames(20)
	check(player.position.x > 50.0, "and walks away from the door")
	_place(player, Vector2(96, 192))
	await _frames(20)


func _run() -> void:
	var world: Node = get_parent()
	var player: Player = world.get("player")
	player.scripted = true
	for node: Node in get_tree().get_nodes_in_group(&"enemies"):
		node.queue_free()
	world.set("doze", false)  # or a test goblin could nod off in the middle of a check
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
	goblin.awareness = Enemy.Awareness.ALERT
	await _frames(10)
	player.face(1)
	await _swing(player)
	check(goblin.hp == 1, "one swing takes one health from the goblin, has %d" % goblin.hp)
	goblin.position = player.position + Vector2(20, 0)
	await _frames(5)
	await _swing(player)
	check(not is_instance_valid(goblin) or goblin.dead, "a second swing kills it")

	_village(world, player)
	await _doors(world, player)
	await _climbing(player)
	await _stealth(world, player)
	await _senses_view(world, player)
	await _bodies(world, player)
	await _cone(world, player)
	await _sleeping(world, player)
	await _sprinting(player)
	await _dashing(player)
	await _leaping(player)
	await _easy_walls(player)
	await _charging(world, player)
	await _slamming(world, player)
	await _noises(world, player)
	await _blocking(world, player)
	await _parrying(world, player)

	_place(player, Vector2(96, 192))
	await _frames(40)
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
	check(from.x - wolf.position.x > 60.0, "the pounce covers ground, %.0f px" % (from.x - wolf.position.x))
	check(player.hp < player.max_hp, "the pounce hits a player in its path")
	check(wolf.state == Wolf.State.PROWL and wolf.is_on_floor(), "the wolf lands and prowls again")

	await _frames(40)
	player.hp = 1
	player.take_hit(1, player.position.x + 5.0)
	check(player.dead, "the player dies at zero health")

	print("RESULT %d/%d" % [_passed, _passed + _failed])
	get_tree().quit(1 if _failed > 0 else 0)
