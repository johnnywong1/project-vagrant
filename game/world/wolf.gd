## Wolf: runs you down, hops at close range and pounces in a long arc from farther off.
## The frames and how far each attack travels come from the art (sprites.json "motion").
class_name Wolf
extends Actor

enum State { PROWL, ATTACK }

const SPEED := 95.0
## first airborne frame, and the frame where it lands
const AIRBORNE := {"hop": Vector2i(1, 2), "pounce": Vector2i(2, 6)}

var target: Player
var ai_on: bool = true
var state: State = State.PROWL
var attack_name: String = ""
var _cooldown: float = 1.0
var _clock: float = 0.0
var _from: Vector2
var _reach: float = 0.0
var _has_hit: bool = false


func _init() -> void:
	setup("wolf", Vector2(24, 15), 3)


func start_attack(kind: String, distance: float) -> void:
	state = State.ATTACK
	attack_name = kind
	_clock = 0.0
	_has_hit = false
	_from = global_position
	var dx: Array = _motion()["dx"]
	var full: float = dx[-1]
	_reach = full * clampf(distance / full, 0.45, 1.15)
	sprite.stop()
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
		if ai_on and is_instance_valid(target) and not target.dead:
			_prowl()
	move_and_slide()
	play(&"run" if absf(velocity.x) > 2.0 else &"idle")


func _prowl() -> void:
	var to: Vector2 = target.global_position - global_position
	var dist: float = absf(to.x)
	if absf(to.y) > 40.0 or dist > 220.0:
		return
	face(int(signf(to.x)))
	if _cooldown <= 0.0 and is_on_floor() and dist < 42.0:
		start_attack("hop", dist)
	elif _cooldown <= 0.0 and is_on_floor() and dist > 60.0 and dist < 160.0:
		start_attack("pounce", dist)
	elif dist > 36.0:
		velocity.x = SPEED * facing


func _follow_arc(delta: float) -> void:
	_clock += delta * 1000.0
	var motion: Dictionary = _motion()
	var ms: Array = motion["ms"]
	var air: Vector2i = AIRBORNE[attack_name]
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
	move_and_collide(goal - global_position)
	sprite.frame = frame
	if not _has_hit and frame >= air.x and frame <= air.y and is_instance_valid(target):
		if hurtbox().grow(2.0).intersects(target.hurtbox()):
			_has_hit = target.take_hit(1, global_position.x)


func _end_attack() -> void:
	state = State.PROWL
	_cooldown = 1.4
	sprite.play(&"idle")


func take_hit(damage: int, from_x: float) -> bool:
	var landed: bool = super.take_hit(damage, from_x)
	if landed and state == State.ATTACK and not dead:
		_end_attack()
		_cooldown = 0.8
	return landed
