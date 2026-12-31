## Keeps the player and enemies out of each other. Actors still ignore one another in physics (nobody
## stands on a head or catches on a corner); after everyone has moved, this pushes apart sideways any
## pair that overlaps, the way fighting games treat their "pushboxes". Whoever walked, dashed or leapt
## into the other is the one moved back, so a body stops you but can't be shoved along.
class_name Pushboxes
extends Node

const MAX_PUSH := 6.0  # px a tick: faster than a dash, so nothing gets through; a fall slides off
const JUMPED := 12.0   # a change this big in one tick is a teleport, not a step
const SKIN := 0.01
## The player is fixed to the level in these, so only the enemy gives way.
const HELD: Array[Player.State] = [Player.State.CLIMB, Player.State.HANG, Player.State.PULL_UP]

var player: Player
var _last: Dictionary = {}  # enemy id -> where both were and which side it was on


func _init() -> void:
	process_physics_priority = 10  # after the actors have moved


func _physics_process(_delta: float) -> void:
	if player.dead:
		return
	for node: Node in get_tree().get_nodes_in_group(&"enemies"):
		_separate(node as Enemy)


func _separate(enemy: Enemy) -> void:
	var mine: Rect2 = player.hurtbox()
	var theirs: Rect2 = enemy.pushbox()
	var dx: float = enemy.global_position.x - player.global_position.x
	var level: bool = mine.position.y < theirs.end.y and theirs.position.y < mine.end.y
	var id: int = enemy.get_instance_id()
	var before: Dictionary = _last.get(id, {})
	var side: float = signf(dx) if dx != 0.0 else float(player.facing)
	# side by side last tick too: it can't have changed sides, however deep it got
	if level and before.get("level", false) and absf(dx - float(before["dx"])) < JUMPED:
		side = before["side"]
	var need: float = (mine.end.x - theirs.position.x if side > 0.0 else theirs.end.x - mine.position.x) + SKIN
	if level and need > SKIN:
		var share: float = 0.0  # how much of the push the player takes; none if the enemy only turned round
		if not before.is_empty():
			var forward: float = maxf(0.0, (player.global_position.x - float(before["px"])) * side)
			var oncoming: float = maxf(0.0, (float(before["ex"]) - enemy.global_position.x) * side)
			if forward + oncoming > 0.0:
				share = forward / (forward + oncoming)
		var held: bool = player.state in HELD
		if held:
			share = 0.0
		var left: float = minf(need, maxf(MAX_PUSH, enemy.push_speed))
		left -= _shove(player, -side * left * share)
		left -= _shove(enemy, side * left)
		if left > SKIN and not held:  # the enemy is against a wall
			_shove(player, -side * left)
	_last[id] = {
		"px": player.global_position.x, "ex": enemy.global_position.x,
		"dx": enemy.global_position.x - player.global_position.x, "side": side, "level": level,
	}


## Moves a body sideways as far as the level lets it, and says how far that was.
func _shove(body: Actor, by: float) -> float:
	if absf(by) < 0.001:
		return 0.0
	var from: float = body.global_position.x
	body.move_and_collide(Vector2(by, 0))
	return absf(body.global_position.x - from)
