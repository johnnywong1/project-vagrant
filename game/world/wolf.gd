## Wolf: patrols, and once it sees you runs you down, bites at close range and pounces in a long arc from farther off.
## The frames and how far each attack travels come from the art (sprites.json "motion").
class_name Wolf
extends Enemy

enum State { PROWL, ATTACK }

const SPEED := 95.0
## the frames that carry it forward: the first one, and the one after the last
const MOVES := {"bite": Vector2i(2, 3), "pounce": Vector2i(3, 7)}
## the first and last frame that can hurt; before them is the wind-up, after them the follow-through
const STRIKES := {"bite": Vector2i(2, 3), "pounce": Vector2i(3, 6)}
const REST := {"bite": 0.9, "pounce": 1.4}
const NOSE := 29.0         # px from the feet, as drawn: a blade that meets the head hits
const TAIL := 20.0
const MUZZLE := 39.0       # px kept clear in front: the nose and room for the player's shield
const SHIELD := 11.0       # a bite is stopped this much sooner by a raised block
const RUMP := 22.0         # and behind
const BITE_FROM := 58.0
const POUNCE_FROM := 66.0
const POUNCE_TO := 160.0
const HEADROOM := 14.0     # coming down this close above the player, it already makes way
const SLIDE := 8.0         # px a tick, off the player's head

var state: State = State.PROWL
var attack_name: String = ""
var _cooldown: float = 1.0
var _clock: float = 0.0
var _from: Vector2
var _along: float = 0.0  # x the arc had reached last tick
var _reach: float = 0.0
var _has_hit: bool = false


func _init() -> void:
	setup("wolf", Vector2(24, 15), 3)
	patrol_range = 80.0
	patrol_speed = 36.0
	search_speed = 60.0
	sight = 160.0
	mark_height = 39.0
	push_speed = 11.0  # a long body takes too long to clear at the usual speed


func start_attack(kind: String, distance: float) -> void:
	state = State.ATTACK
	attack_name = kind
	_clock = 0.0
	_has_hit = false
	_from = global_position
	_along = _from.x
	var dx: Array = _motion()["dx"]
	_reach = dx[-1]
	if kind == "pounce":  # comes down with its jaws on the player, not its feet
		_reach = clampf(distance - MUZZLE, 24.0, _reach)
	sprite.stop()
	sprite.speed_scale = 1.0
	sprite.animation = kind
	sprite.frame = 0


func _motion() -> Dictionary:
	return Game.sheets[sheet]["motion"][attack_name]


func _physics_process(delta: float) -> void:
	tick(delta)
	_cooldown -= delta
	if dead:
		velocity.x = 0.0
		move_and_slide()
		return
	if state == State.ATTACK:
		_follow_arc(delta)
		return
	if in_control():
		velocity.x = 0.0
		if ai_on and is_instance_valid(target):
			if aware(delta):
				_prowl()
			else:
				velocity.x = roam(delta)
	if state == State.ATTACK:
		return
	move_and_slide()
	sprite.speed_scale = clampf(absf(velocity.x) / SPEED, 0.45, 1.0) if absf(velocity.x) > 2.0 else 1.0
	play(&"run" if absf(velocity.x) > 2.0 else &"idle")


func _prowl() -> void:
	var to: Vector2 = target.global_position - global_position
	var dist: float = absf(to.x)
	if absf(to.y) > 40.0 or dist > 220.0:
		return
	face(int(signf(to.x)))
	if _cooldown <= 0.0 and is_on_floor() and dist < BITE_FROM:
		start_attack("bite", dist)
	elif _cooldown <= 0.0 and is_on_floor() and dist > POUNCE_FROM and dist < POUNCE_TO:
		start_attack("pounce", dist)
	elif dist > MUZZLE + 8.0:
		velocity.x = SPEED * facing


func _follow_arc(delta: float) -> void:
	_clock += delta * 1000.0
	var motion: Dictionary = _motion()
	var ms: Array = motion["ms"]
	var air: Vector2i = MOVES[attack_name]
	var frame: int = 0
	var left: float = _clock
	while frame < ms.size() and left >= float(ms[frame]):
		left -= float(ms[frame])
		frame += 1
	if frame >= ms.size():
		_end_attack()
		return
	var takeoff: float = 0.0
	var flight: float = 0.0
	for i: int in air.y:
		if i < air.x:
			takeoff += float(ms[i])
		else:
			flight += float(ms[i])
	var progress: float = clampf((_clock - takeoff) / flight, 0.0, 1.0)
	var heights: Array = motion["dy"]
	var peak: float = -float(heights.min())
	var goal: Vector2 = _from + Vector2(_reach * progress * facing, -peak * sin(PI * progress))
	velocity = Vector2.ZERO
	# x moves by steps, so ground lost against the player's body is not made up by jumping through them
	# one axis at a time: a single slanted move would lose its x on touching the floor
	var falling: bool = goal.y > global_position.y + 0.01
	move_and_collide(Vector2(_free_step(goal.x - _along, falling), 0))
	if not falling or not _slides_off():
		move_and_collide(Vector2(0, goal.y - global_position.y))
	_along = goal.x
	sprite.frame = frame
	var strike: Vector2i = STRIKES[attack_name]
	if not _has_hit and frame >= strike.x and frame <= strike.y and is_instance_valid(target):
		if attack_box().intersects(target.hurtbox()):
			_has_hit = target.take_hit(1, global_position.x)


## As much of a step forward as leaves the player in front of its nose. In the air it may pass over them.
func _free_step(step: float, falling: bool) -> float:
	if not is_instance_valid(target) or target.dead:
		return step
	var body: Rect2 = pushbox()
	var other: Rect2 = target.hurtbox()
	if falling:
		body.size.y += HEADROOM
	if body.position.y >= other.end.y or other.position.y >= body.end.y:
		return step
	var gap: float = other.position.x - body.end.x if facing > 0 else body.position.x - other.end.x
	if gap < -body.size.x / 2.0:  # already past them
		return step
	return clampf(gap, 0.0, absf(step)) * signf(step)


## Coming down on the player's head: slips off to the nearer side. True while it still rests on them.
func _slides_off() -> bool:
	if not is_instance_valid(target) or target.dead:
		return false
	var body: Rect2 = pushbox()
	var other: Rect2 = target.hurtbox()
	var above: float = other.position.y - body.end.y
	if above < 0.0 or above > HEADROOM or body.position.x >= other.end.x or other.position.x >= body.end.x:
		return false
	var left: float = body.end.x - other.position.x
	var right: float = other.end.x - body.position.x
	var from: float = global_position.x
	move_and_collide(Vector2(-minf(left, SLIDE) if left < right else minf(right, SLIDE), 0))
	return absf(global_position.x - from) > 0.5 and above < 6.0 and minf(left, right) > SLIDE


## A bite reaches as far as the jaws do in the lunge. In a pounce the claws come first, then the body.
func attack_box() -> Rect2:
	if attack_name == "bite":
		return HB.box(global_position, facing, 6, -22, 36 + _shield(), 22)
	return HB.box(global_position, facing, -8, -20, 50, 24)


## Its head sticks out well past its feet, so the player and their shield are kept off that too.
func pushbox() -> Rect2:
	return HB.box(global_position, facing, -RUMP, -body_size.y, RUMP + MUZZLE + _shield(), body_size.y)


## The jaws close on a raised shield, not on the player behind it.
func _shield() -> float:
	if state != State.ATTACK or attack_name != "bite" or not is_instance_valid(target) or not target.blocking:
		return 0.0
	return SHIELD if HB.in_front(target.global_position.x, target.facing, global_position.x) else 0.0


func hurtbox() -> Rect2:
	return HB.box(global_position, facing, -TAIL, -body_size.y, TAIL + NOSE, body_size.y)


## The whole leap is one long hit, so it can be parried at any point in the air; a bite, as the jaws close.
func strike_in() -> float:
	if state != State.ATTACK or _has_hit:
		return INF
	var strike: Vector2i = STRIKES[attack_name]
	if sprite.frame > strike.y:
		return INF
	var left: float = -_clock
	var ms: Array = _motion()["ms"]
	for i: int in strike.x:
		left += float(ms[i])
	return maxf(0.0, left / 1000.0)


func parried(from_x: float, stun: float = PARRY_STUN) -> void:
	_end_attack()
	super(from_x, stun)


func _end_attack() -> void:
	state = State.PROWL
	_cooldown = REST.get(attack_name, 1.0)
	sprite.play(&"idle")


func take_hit(damage: int, from_x: float) -> bool:
	var landed: bool = super.take_hit(damage, from_x)
	if landed and state == State.ATTACK and not dead:
		_end_attack()
		_cooldown = 0.8
	return landed
