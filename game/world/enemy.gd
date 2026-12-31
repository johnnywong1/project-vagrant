## Enemy: what every enemy shares. It patrols, hears noises (?) and sees the player (!).
## Some kinds doze off: asleep it sees nothing and only a loud noise close by or a hit wakes it.
## A kind sets the numbers in `_init`, calls `aware()` each frame, and fights when that is true
## or moves by `roam()` when it is not.
class_name Enemy
extends Actor

enum Awareness { CALM, SUSPICIOUS, ALERT }

const REACT := 0.4         # hears something: stands still this long before turning
const LOOK_AROUND := 4.0   # stays at the noise this long, then goes back to its patrol
const GIVE_UP := 8.0       # longest search if it can't get there
const ALERT_PAUSE := 0.3   # sees the player: time to react before it moves
const LOSE_SIGHT := 0.6
const PATROL_REST := 1.2
const CHEST := Vector2(0, -10)  # the part of the player it has to see, from the feet
const PARRY_STUN := 1.0    # parried: stands open this long
const BLOCK_STUN := 0.3    # stopped by a perfect block: thrown back as far, but open only this long
const WAKE_NOISE := 80.0   # asleep: quieter noises never wake it, however close
const SLEEP_HEARING := 0.4 # asleep: the part of a loud noise's reach that still wakes it
const GROGGY := 0.8        # woken by a noise: stands this long before it looks

var target: Player: set = _set_target
var ai_on: bool = true
var awareness: Awareness = Awareness.CALM
var patrols: bool = true        # false: a guard that stands where it was placed
var patrol_range: float = 48.0  # px to each side of home
var patrol_speed: float = 20.0
var search_speed: float = 30.0
var sight: float = 120.0
var view_angle: float = 32.0        # degrees to each side of straight ahead: the sight cone
var alert_view_angle: float = 60.0  # wider once it is after the player
var mark_height: float = 35.0   # px from the feet to the top of the ? or !
var push_speed: float = 0.0     # px a tick it may be moved off the player, if faster than usual
var asleep: bool = false
var awake_for := Vector2.ZERO   # shortest and longest wait before it dozes off; zero: never sleeps
var asleep_for := Vector2(8.0, 16.0)
var _sleep_in: float = 0.0
var _wake_in: float = 0.0
var _home: Vector2
var _way: int = -1
var _rest: float = 0.0
var _clue: Vector2
var _pause: float = 0.0
var _looking: float = 0.0
var _searching: float = 0.0
var _unseen: float = 0.0
var _stun_left: float = 0.0


func _ready() -> void:
	super()
	_home = global_position
	_way = facing
	var mark := AwarenessMark.new()
	mark.enemy = self
	add_child(mark)
	var snore := SnoreBubble.new()
	snore.enemy = self
	add_child(snore)
	_sleep_in = randf_range(awake_for.x, awake_for.y)


func tick(delta: float) -> void:
	super(delta)
	if _stun_left > 0.0:
		_stun_left -= delta
		velocity.x = move_toward(velocity.x, 0.0, 300.0 * delta)
		if _hurt_left <= 0.0:
			sprite.self_modulate = Color(0.65, 0.75, 1.15)


func in_control() -> bool:
	return super() and _stun_left <= 0.0


func is_stunned() -> bool:
	return _stun_left > 0.0


## Seconds until its attack can hit, zero or less while it can, INF when it is not attacking.
func strike_in() -> float:
	return INF


## The space the player is kept out of; larger than the body for a kind whose head sticks out.
func pushbox() -> Rect2:
	return hurtbox()


## Where its attack hits.
func attack_box() -> Rect2:
	return hurtbox()


## The player's blade or a perfect block met its attack: no damage, but it is thrown back, the attack
## is lost and it stands open for `stun` seconds.
## A kind overrides this to leave its attack, then calls super.
func parried(from_x: float, stun: float = PARRY_STUN) -> void:
	_stun_left = stun
	velocity = Vector2(70.0 if global_position.x >= from_x else -70.0, -60.0)


## Dozes off where it stands, for `seconds` unless something wakes it first.
func sleep(seconds: float) -> void:
	asleep = true
	_wake_in = seconds
	awareness = Awareness.CALM
	velocity.x = 0.0


func wake() -> void:
	if not asleep:
		return
	asleep = false
	_sleep_in = randf_range(awake_for.x, awake_for.y)
	_rest = PATROL_REST


## How far a noise of this reach carries to it, as it is now.
func hearing(radius: float) -> float:
	if not asleep:
		return radius
	return radius * SLEEP_HEARING if radius >= WAKE_NOISE else 0.0


func is_unaware() -> bool:
	return awareness == Awareness.CALM


func hear(at: Vector2, radius: float) -> void:
	if dead or not ai_on or awareness == Awareness.ALERT or global_position.distance_to(at) > hearing(radius):
		return
	if awareness == Awareness.CALM:
		_pause = GROGGY if asleep else REACT
	wake()
	_suspect(at)


func can_see() -> bool:
	if asleep or not is_instance_valid(target) or target.dead:
		return false
	return in_view(target.global_position) and ray(eyes(), target.global_position + CHEST).is_empty()


## Inside the sight cone, walls aside, for a player whose feet are here. The cone opens from the eyes
## the way it faces, and is wider and longer once it is alert. Hearing is a circle, in hear().
func in_view(feet: Vector2) -> bool:
	if asleep:
		return false
	var to: Vector2 = feet + CHEST - eyes()
	var alert: bool = awareness == Awareness.ALERT
	if to.length() > sight * (1.5 if alert else 1.0):
		return false
	var half: float = deg_to_rad(alert_view_angle if alert else view_angle)
	return absf(Vector2(facing, 0).angle_to(to)) <= half


func eyes() -> Vector2:
	return global_position - Vector2(0, body_size.y - 3.0)


## Updates what it knows. True when it has seen the player and may act on it.
func aware(delta: float) -> bool:
	_pause -= delta
	if can_see():
		_unseen = 0.0
		_clue = target.global_position
		if awareness != Awareness.ALERT:
			_spot()
	elif awareness == Awareness.ALERT:
		_unseen += delta
		if not is_instance_valid(target) or target.dead:
			_calm_down()
		elif _unseen > LOSE_SIGHT:
			_suspect(_clue)
	return awareness == Awareness.ALERT and _pause <= 0.0


## Speed to walk at while not fighting: along the patrol, or toward what it heard.
func roam(delta: float) -> float:
	if asleep:
		_wake_in -= delta
		if _wake_in <= 0.0:
			wake()
		return 0.0
	if awareness == Awareness.CALM and awake_for.y > 0.0 and is_on_floor():
		_sleep_in -= delta
		if _sleep_in <= 0.0:
			sleep(randf_range(asleep_for.x, asleep_for.y))
			return 0.0
	match awareness:
		Awareness.SUSPICIOUS:
			return _search(delta)
		Awareness.CALM:
			return _patrol(delta)
	return 0.0


func take_hit(damage: int, from_x: float) -> bool:
	var landed: bool = super.take_hit(damage, from_x)
	if landed:
		wake()
	if landed and not dead and is_instance_valid(target):
		_clue = target.global_position
		_spot()
	return landed


func _set_target(player: Player) -> void:
	target = player
	if player != null and not player.noise.is_connected(hear):
		player.noise.connect(hear)


func _spot() -> void:
	awareness = Awareness.ALERT
	_pause = ALERT_PAUSE
	_unseen = 0.0
	face(int(signf(_clue.x - global_position.x)))


func _suspect(at: Vector2) -> void:
	awareness = Awareness.SUSPICIOUS
	_clue = at
	_looking = LOOK_AROUND
	_searching = GIVE_UP


func _calm_down() -> void:
	awareness = Awareness.CALM
	_rest = 0.0
	if absf(global_position.y - _home.y) > 8.0:
		_home = global_position  # it dropped off its platform: patrol down here now


func _search(delta: float) -> float:
	if _pause > 0.0:
		return 0.0
	_searching -= delta
	var way: int = int(signf(_clue.x - global_position.x))
	if absf(_clue.x - global_position.x) > 6.0:
		face(way)
		if not _blocked(way) and _searching > 0.0:
			return way * search_speed
	_looking -= delta
	if _looking <= 0.0:
		_calm_down()
	return 0.0


func _patrol(delta: float) -> float:
	var off: float = global_position.x - _home.x
	if _rest > 0.0:
		_rest -= delta
		if _rest <= 0.0 and patrols:
			_way = -_way
		return 0.0
	if not patrols:
		if absf(off) < 3.0:
			return 0.0
		_way = -int(signf(off))
	if off * _way >= patrol_range or _blocked(_way):
		_rest = PATROL_REST
		return 0.0
	face(_way)
	return _way * patrol_speed


## A wall in the way, or no ground to step on.
func _blocked(way: int) -> bool:
	if not is_on_floor():
		return false
	var ahead: float = way * (body_size.x / 2.0 + 3.0)
	var chest: Vector2 = global_position - Vector2(0, 6)
	var toe: Vector2 = global_position + Vector2(ahead, -2)
	return not ray(chest, chest + Vector2(ahead, 0)).is_empty() or ray(toe, toe + Vector2(0, 8)).is_empty()
