## The player: walk, sprint, sneak, jump, dash, swing, parry, block, climb walls and hang from ledges.
## Reads the input map unless `scripted` is set (tests).
class_name Player
extends Actor

## Something enemies can hear: where, and how far it carries in pixels.
signal noise(at: Vector2, radius: float)
## What the person playing hears; a name in GameAudio.VOLUME.
signal sounded(sound: String)

enum State { MOVE, CLIMB, HANG, PULL_UP, DASH, STAGGERED, COLLAPSED, SLAM, LOWER }

const SPEED := 80.0
const SPRINT_SPEED := 120.0
const SNEAK_SPEED := 36.0
const JUMP := -230.0
const HIT_FRAMES: Array[int] = [1, 2]
const SNEAK_ATTACK := 3  # damage to an enemy that has noticed nothing

const CHARGE_TIME := 1.0  # from pressing attack to a full charge
const CHARGE_HALF := 0.6  # let go from here on for the middle damage
const CHARGE_SPEED := 36.0  # as slow as sneaking, and as silent
const CHARGE_COLOR := Color("ff8a30")  # the glow as a charge begins; it whitens from here
## Damage by charge: a quick or early swing, half charged, fully charged.
const CHARGE_DAMAGE: Array[int] = [1, 2, 5]
const CHARGE_SNEAK: Array[int] = [SNEAK_ATTACK, 5, 10]

const BLOCK_COST := 0.35  # per damage stopped, in parts of a full stamina bar
const BLOCK_SPEED := 24.0
const PERFECT_BLOCK := 0.1  # a hit this soon after raising the block costs nothing
const BLOCK_REST := 0.25    # the block must be down this long before it can be perfect again
const STAGGER_TIME := 0.7
const COLLAPSE_SHORT := 0.3  # stamina missing for a block: this much or more knocks the player down
const COLLAPSE_TIME := 1.3

const DASH_SPEED := 220.0
const DASH_TIME := 0.18
const DASH_REST := 0.5  # from the end of one dash to the next

const SLAM_SPEED := 380.0
const SLAM_DRIFT := 40.0
const SLAM_DAMAGE := 2
const SLAM_SNEAK := 10    # damage to an enemy that has noticed nothing
const SLAM_REST := 0.3    # stuck in place after landing

const WALL_JUMP := -180.0
const WALL_JUMP_COST := 0.4  # as much height as climbing would give, so it can't beat the stamina limit
const LEAP_TIME := 0.15      # carried away from the wall this long, whatever is pressed
const WALL_GRACE := 0.2      # after leaving a wall, or passing close to one in the air, a jump still kicks off it
const WALL_STICK := 0.15     # keeps hold this long after the push toward the wall ends
const WALL_NEAR := 6.0       # px from the body to a wall that can still be kicked off
const JUMP_BUFFER := 0.12    # a jump pressed this early still happens when the ground or a wall is reached

const CLIMB_SPEED := 32.0
## Seconds a full stamina bar lasts while doing each, and how long it takes to refill on the ground.
const CLIMB_TIME := 1.5
const CLING_TIME := 3.0
const REFILL_TIME := 1.0

const HANDS := 17.0  # the feet hang this far below the ledge
const PULL_TIME := 0.24
const LOWER_TIME := 0.32  # walking off an edge into a hang
const WALL_CLEAR := 8.0  # no grabbing a wall with the ground this close below
const REGRAB := 0.25  # after letting go, before the hands catch again

const STEP_EVERY := 0.3
const SPRINT_STEP_EVERY := 0.22
## How far each action carries, in pixels (16 to a tile). Sneaking, hanging and holding still are silent.
const CLIMB_NOISE := 16.0  # each hold, and pulling up a ledge
const WALK_NOISE := 48.0   # each step
const JUMP_NOISE := 64.0
const SWING_NOISE := 72.0  # a miss
const LAND_NOISE := 72.0
const SPRINT_NOISE := 88.0 # each step
const DASH_NOISE := 96.0
const PERFECT_NOISE := 96.0
const HIT_NOISE := 120.0
const BLOCK_NOISE := 128.0
const PARRY_NOISE := 144.0
const BREAK_NOISE := 160.0 # a block that fails
const SLAM_NOISE := 192.0
const HARD_LANDING := 200.0  # px/s: a drop of two tiles or more

var scripted: bool = false
var want_dir: float = 0.0
var want_jump: bool = false
var want_attack: bool = false
var want_charge: bool = false # held: the attack button is still down
var want_dash: bool = false
var want_block: bool = false  # held
var want_sneak: bool = false  # held
var want_sprint: bool = false # held
var want_up: bool = false     # held
var want_down: bool = false   # held
var attacking: bool = false
## True while the blade is held back after the wind-up, until the button is let go.
var charging: bool = false
var state: State = State.MOVE
var stamina: float = 1.0      # 0 to 1
## True while the walk button is held on the ground: slow and silent.
var sneaking: bool = false
## True while the sprint button is held and the player runs. A jump keeps the speed.
var sprinting: bool = false
## True while the block is up. It stops hits from the front only.
var blocking: bool = false
var _perfect_left: float = 0.0
var _block_rest: float = 0.0
var _dash_left: float = 0.0
var _dash_rest: float = 0.0
var _stagger_left: float = 0.0  # also counts down a collapse
var _air_dash: bool = true     # one per jump or fall; the ground, a ledge or a wall gives it back
var _dash_level: bool = false  # started in the air: no falling until it ends
var _parried: bool = false     # this swing parried, so a dash may cut it short
var _slam_rest: float = 0.0
var _leap_left: float = 0.0
var _off_wall_left: float = 0.0
var _off_wall: int = 1         # away from the wall just let go of
var _wall_stick: float = 0.0
var _jump_left: float = 0.0    # a pressed jump still waiting to happen
var _jump_by_up: bool = false  # it came from W, which climbs when pushed toward a wall
var _charge: float = 0.0       # seconds since attack was pressed
var _power: int = 0            # index into CHARGE_DAMAGE for this swing
var _glow: AnimatedSprite2D    # the glowing blade, drawn over the body so darkness can't dim it
var _halo: Sprite2D            # soft light around it, growing with the charge
var _struck: Array[int] = []
var _swung: bool = false
var _up_before: bool = false
var _down_before: bool = false
var _regrab_left: float = 0.0
var _step_left: float = 0.0
var _pull_clock: float = 0.0
var _pull_from: Vector2
var _pull_to: Vector2
var _hang_at: Vector2


func _init() -> void:
	setup("warrior", Vector2(10, 18), 5)


func _ready() -> void:
	super()
	var bar := StaminaBar.new()
	bar.player = self
	add_child(bar)
	_glow = AnimatedSprite2D.new()
	_glow.sprite_frames = sprite.sprite_frames
	_glow.centered = false
	_glow.visible = false
	var bright := CanvasItemMaterial.new()
	bright.light_mode = CanvasItemMaterial.LIGHT_MODE_UNSHADED
	_glow.material = bright
	add_child(_glow)
	_halo = Sprite2D.new()
	_halo.texture = _soft_glow()
	var added := CanvasItemMaterial.new()
	added.light_mode = CanvasItemMaterial.LIGHT_MODE_UNSHADED
	added.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	_halo.material = added
	_halo.visible = false
	add_child(_halo)
	sprite.frame_changed.connect(_show_glow)  # the sprite moves on between physics ticks
	sprite.animation_changed.connect(_show_glow)


func _physics_process(delta: float) -> void:
	tick(delta)
	_regrab_left -= delta
	_perfect_left -= delta
	_block_rest -= delta
	_dash_rest -= delta
	_leap_left -= delta
	_off_wall_left -= delta
	_jump_left -= delta
	if not scripted:
		want_dir = Input.get_axis("move_left", "move_right")
		want_jump = Input.is_action_just_pressed("jump")
		want_attack = Input.is_action_just_pressed("attack") and get_viewport().gui_get_hovered_control() == null
		want_charge = Input.is_action_pressed("attack")
		want_dash = Input.is_action_just_pressed("dash")
		want_block = Input.is_action_pressed("block")
		want_sneak = Input.is_action_pressed("sneak")
		want_sprint = Input.is_action_pressed("sprint")
		want_up = Input.is_action_pressed("climb_up")
		want_down = Input.is_action_pressed("climb_down")
	if dead:
		charging = false
		_show_glow()
		velocity.x = 0.0
		move_and_slide()
		return
	if want_jump:
		_jump_left = JUMP_BUFFER if in_control() else delta / 2.0  # thrown back by a hit: this tick or never
		_jump_by_up = want_up and not _up_before
	match state:
		State.MOVE:
			_move(delta)
		State.CLIMB:
			_climb(delta)
		State.HANG:
			_hang(delta)
		State.PULL_UP:
			_pull(delta)
		State.DASH:
			_dash(delta)
		State.STAGGERED:
			_staggered(delta)
		State.COLLAPSED:
			_collapsed(delta)
		State.SLAM:
			_slam(delta)
		State.LOWER:
			_lower(delta)
	if state != State.MOVE:
		blocking = false
		sprinting = false
		_stop_charge()
	_show_glow()
	want_dash = false
	want_jump = false
	want_attack = false
	_up_before = want_up
	_down_before = want_down


## True when the attack is spent, whether it hurt or was blocked.
func take_hit(damage: int, from_x: float) -> bool:
	if blocking and not dead and _hurt_left <= 0.0 and HB.in_front(global_position.x, facing, from_x):
		_block_hit(damage)
		return true
	var landed: bool = super.take_hit(damage, from_x)
	if landed:
		_jump_left = 0.0
		_stop_charge()
	if landed and state != State.MOVE and state != State.COLLAPSED:
		_let_go()
	return landed


func _move(delta: float) -> void:
	var grounded: bool = is_on_floor()
	if grounded:
		_air_dash = true
	if charging and (want_block or want_dash):
		_stop_charge()  # changed their mind
	if want_dash and (grounded or _air_dash) and in_control() and (_parried or (not attacking and _dash_rest <= 0.0)):
		_start_dash(int(signf(want_dir)))
		return
	if want_attack and want_down and not grounded and not attacking and in_control():
		_start_slam()
		return
	sneaking = want_sneak and grounded
	_update_block(grounded)
	# starts on the ground only; in the air it lasts until the button or the direction is let go
	sprinting = want_sprint and want_dir != 0.0 and (grounded or sprinting) and not (want_sneak or blocking or charging)
	if in_control() and _leap_left <= 0.0:
		var speed: float = BLOCK_SPEED if blocking else CHARGE_SPEED if charging else SNEAK_SPEED if want_sneak else SPRINT_SPEED if sprinting else SPEED
		velocity.x = want_dir * speed * (0.35 if attacking and not charging else 1.0)
	if _jump_left > 0.0 and grounded:
		_jump_left = 0.0
		velocity.y = JUMP
		blocking = false
		_sound("jump", JUMP_NOISE)
	elif _jump_left > 0.0 and _off_wall_left > 0.0 and in_control() and not _climb_press(-_off_wall):
		_wall_jump(_off_wall)
	if want_attack and not attacking:
		attacking = true
		blocking = false
		_swung = false
		_parried = false
		_struck.clear()
		_charge = 0.0
		_power = 0
		sprite.speed_scale = 1.0
		sprite.play(&"attack")
	var fall_speed: float = velocity.y
	move_and_slide()
	_feel_walls()
	if want_dir != 0.0 and (not attacking or charging) and not blocking and _leap_left <= 0.0:
		face(int(signf(want_dir)))
	if is_on_floor():
		if not blocking:
			stamina = minf(1.0, stamina + delta / REFILL_TIME)
		if not grounded and fall_speed > HARD_LANDING:
			_sound("land", LAND_NOISE)
	_footsteps(delta)
	if attacking:
		_charge_up(delta)
	if attacking and not charging:
		_parry()
		if sprite.frame in HIT_FRAMES:
			_swing()
		if not sprite.is_playing():
			attacking = false
			_parried = false
	if attacking:
		return
	if blocking:
		_block_pose()
		return
	var moving: bool = absf(velocity.x) > 5.0 and is_on_floor()
	sprite.speed_scale = 1.0
	if sneaking:
		play(&"sneak" if moving else &"sneak_idle")
	else:
		play(&"idle" if not moving else &"sprint" if sprinting else &"walk")
	if in_control():
		if (sneaking or want_down) and is_on_floor():
			_hang_over_edge()
		elif not is_on_floor() and velocity.y >= 0.0 and _regrab_left <= 0.0 and want_dir != 0.0:
			if not _catch_ledge() and stamina > 0.0 and _wall_beside() and _clear_below():
				state = State.CLIMB
				_wall_stick = WALL_STICK
				_air_dash = true


## The swing starts at once. Still holding the button when the wind-up ends keeps the blade back instead,
## so a quick click is never delayed. Letting go swings, harder the longer it was held.
func _charge_up(delta: float) -> void:
	_charge += delta
	if not charging:
		if want_charge and _charge < CHARGE_TIME and sprite.animation == &"attack" and sprite.frame == 0 \
				and time_to_frame(1) <= delta:
			charging = true
		else:
			return
	if want_charge:
		if _power < 2 and _charge >= CHARGE_TIME:
			_power = 2
			var flash := ClashSpark.new()
			flash.color = Color.WHITE
			flash.position = Vector2(-facing * 13.0, -22.0)
			add_child(flash)
		elif _power < 1 and _charge >= CHARGE_HALF:
			_power = 1
		var moving: bool = absf(velocity.x) > 5.0 and is_on_floor()
		play(StringName(("charge_full" if _power == 2 else "charge") + ("_walk" if moving else "")))
		return
	charging = false
	if _power == 2:
		_once(&"charge_swing")
	else:
		_once(&"attack")
		sprite.set_frame_and_progress(HIT_FRAMES[0], 0.0)


## Lowers the blade without swinging: hurt, blocking, dashing or grabbing a ledge.
func _stop_charge() -> void:
	if charging:
		charging = false
		attacking = false


## How far along the held-back blade is, 0 to 1.
func charge_part() -> float:
	return clampf(_charge / CHARGE_TIME, 0.0, 1.0) if charging else 0.0


func is_fully_charged() -> bool:
	return charging and _power == 2


## Animations with a glowing blade have a "_glow" twin holding just the blade. While charging it goes from
## a faint ember to white, with a halo that grows; once full the halo beats.
func _show_glow() -> void:
	var twin := StringName(sprite.animation + "_glow")
	_glow.visible = attacking and sprite.sprite_frames.has_animation(twin)
	if _glow.visible:
		_glow.animation = twin
		_glow.frame = sprite.frame
		_glow.flip_h = sprite.flip_h
		_glow.offset = sprite.offset
		var part: float = charge_part() if charging else 1.0
		var color: Color = CHARGE_COLOR.lerp(Color.WHITE, part * part)
		_glow.modulate = Color(color, 0.35 + 0.65 * part)
		_halo.position = Vector2(-facing * 13.0, -21.0)
		var beat: float = 0.12 * sin(_charge * 14.0) if part >= 1.0 else 0.0
		_halo.scale = Vector2.ONE * (0.45 + 0.55 * part + beat)
		_halo.modulate = Color(color, 0.25 + 0.45 * part)
	_halo.visible = _glow.visible and charging


## Fades in hard steps, like the lamps.
static func _soft_glow() -> GradientTexture2D:
	var steps := Gradient.new()
	steps.interpolation_mode = Gradient.GRADIENT_INTERPOLATE_CONSTANT
	steps.offsets = PackedFloat32Array([0.0, 0.25, 0.5, 0.75, 0.98])
	steps.colors = PackedColorArray([Color(1, 1, 1, 0.8), Color(1, 1, 1, 0.5), Color(1, 1, 1, 0.28), Color(1, 1, 1, 0.12), Color(1, 1, 1, 0)])
	var glow := GradientTexture2D.new()
	glow.gradient = steps
	glow.width = 48
	glow.height = 48
	glow.fill = GradientTexture2D.FILL_RADIAL
	glow.fill_from = Vector2(0.5, 0.5)
	glow.fill_to = Vector2(1.0, 0.5)
	return glow


## The block goes up only on the ground, and keeps facing the way it was raised.
func _update_block(grounded: bool) -> void:
	var raised: bool = want_block and grounded and not attacking and in_control()
	if raised and not blocking and _block_rest <= 0.0:
		_perfect_left = PERFECT_BLOCK
	if raised:
		_block_rest = BLOCK_REST
	else:
		_perfect_left = 0.0
	blocking = raised


## Without the stamina to pay for it the block breaks: a little short staggers, far short collapses.
func _block_hit(damage: int) -> void:
	if _perfect_left > 0.0:
		_sound("perfect_block", PERFECT_NOISE)
		_spark(ClashSpark.PERFECT)
		_once(&"perfect_block")
		_repel()
		return
	var short: float = BLOCK_COST * damage - stamina
	stamina = maxf(0.0, -short)
	if short <= 0.0:
		_sound("block", BLOCK_NOISE)
	else:
		_sound("break", BREAK_NOISE)
	if short <= 0.0:
		_spark(ClashSpark.BLOCK)
		_once(&"block_hit")
		return
	_spark(ClashSpark.BROKEN)
	blocking = false
	var collapse: bool = short >= COLLAPSE_SHORT
	state = State.COLLAPSED if collapse else State.STAGGERED
	_stagger_left = COLLAPSE_TIME if collapse else STAGGER_TIME
	_once(&"collapse" if collapse else &"stagger")
	velocity = Vector2(-facing * 70.0, 0.0)


## A perfect block throws back whoever it stopped as far as a parry does, but leaves them open only briefly.
func _repel() -> void:
	for node: Node in get_tree().get_nodes_in_group(&"enemies"):
		var enemy: Enemy = node
		if enemy.strike_in() <= 0.0 and enemy.attack_box().intersects(hurtbox()) \
				and HB.in_front(global_position.x, facing, enemy.global_position.x):
			enemy.parried(global_position.x, Enemy.BLOCK_STUN)


## Raise once, then brace or creep behind the shield; a hit's recoil plays out first.
func _block_pose() -> void:
	var now: StringName = sprite.animation
	if now in [&"block_raise", &"block_hit", &"perfect_block"] and sprite.is_playing():
		return
	sprite.speed_scale = 1.0
	if not (now.begins_with("block") or now == &"perfect_block"):
		_once(&"block_raise")
	else:
		play(&"block_walk" if absf(velocity.x) > 5.0 else &"block_hold")


## Starts an animation from its first frame.
func _once(anim: StringName) -> void:
	sprite.stop()
	sprite.speed_scale = 1.0
	sprite.play(anim)


func _staggered(delta: float) -> void:
	sneaking = false
	_stagger_left -= delta
	velocity.x = move_toward(velocity.x, 0.0, 200.0 * delta)
	move_and_slide()
	sprite.self_modulate = Color(0.65, 0.75, 1.15)
	if _stagger_left <= 0.0:
		state = State.MOVE


## Down on the knees and open to hits, which do not cut it short.
func _collapsed(delta: float) -> void:
	sneaking = false
	_stagger_left -= delta
	velocity.x = move_toward(velocity.x, 0.0, 200.0 * delta)
	move_and_slide()
	if _hurt_left <= 0.0:
		sprite.self_modulate = Color(0.65, 0.75, 1.15)
	if _stagger_left <= 0.0:
		state = State.MOVE


## Straight down, hurting whatever is underneath, then everything beside the landing.
func _start_slam() -> void:
	state = State.SLAM
	sneaking = false
	_slam_rest = 0.0
	_struck.clear()
	_once(&"slam_start")


func _slam(delta: float) -> void:
	if _slam_rest > 0.0:
		_slam_rest -= delta
		velocity.x = 0.0
		move_and_slide()
		if _slam_rest <= 0.0:
			state = State.MOVE
		return
	if sprite.animation != &"slam_start" or not sprite.is_playing():
		play(&"slam_fall")
	velocity = Vector2(want_dir * SLAM_DRIFT, SLAM_SPEED)
	move_and_slide()
	_strike(HB.box(global_position, facing, -9, -16, 18, 22), SLAM_DAMAGE, SLAM_SNEAK)
	if is_on_floor():
		_strike(HB.box(global_position, facing, -20, -14, 40, 16), SLAM_DAMAGE, SLAM_SNEAK)
		_slam_rest = SLAM_REST
		_once(&"slam_land")
		_sound("slam", SLAM_NOISE)  # after the hits, so it never spoils a sneak attack


## Quick, but no protection: it can be hit all the way through. In the air it flies level.
func _start_dash(dir: int) -> void:
	face(dir)
	state = State.DASH
	attacking = false
	_parried = false
	_dash_level = not is_on_floor()
	if _dash_level:
		_air_dash = false
	sneaking = false
	_dash_left = DASH_TIME
	_once(&"dash")
	_sound("dash", DASH_NOISE)


func _dash(delta: float) -> void:
	_dash_left -= delta
	velocity.x = facing * DASH_SPEED
	if _dash_level:
		velocity.y = 0.0
	move_and_slide()
	if _dash_left <= 0.0:
		state = State.MOVE
		_dash_rest = DASH_REST


## Blade meets an enemy's attack as both begin to hit: neither is hurt and the enemy is left open.
func _parry() -> void:
	var mine: float = time_to_frame(HIT_FRAMES[0])
	for node: Node in get_tree().get_nodes_in_group(&"enemies"):
		var enemy: Enemy = node
		if enemy.get_instance_id() in _struck or not HB.clash(mine, enemy.strike_in()):
			continue
		if _blade().intersects(enemy.attack_box()) and HB.in_front(global_position.x, facing, enemy.global_position.x):
			_struck.append(enemy.get_instance_id())
			enemy.parried(global_position.x)
			_parried = true
			_once(&"parry")
			_spark(ClashSpark.PARRY)
			_sound("parry", PARRY_NOISE)


func _spark(color: Color) -> void:
	var spark := ClashSpark.new()
	spark.color = color
	spark.position = global_position + Vector2(facing * 13.0, -13.0)
	get_parent().add_child(spark)


func _footsteps(delta: float) -> void:
	if sneaking or charging or not is_on_floor() or absf(velocity.x) < SNEAK_SPEED:
		_step_left = 0.0
		return
	_step_left -= delta
	if _step_left <= 0.0:
		_step_left = SPRINT_STEP_EVERY if sprinting else STEP_EVERY
		if sprinting:
			_sound("step", SPRINT_NOISE)
		else:
			_sound("walk", WALK_NOISE)


## Every sound the player makes goes through here. Enemies hear it within `radius`, or not at all at 0.
func _sound(sound: String, radius: float = 0.0) -> void:
	sounded.emit(sound)
	if radius > 0.0:
		noise.emit(global_position, radius)


## Close to a wall in the air, holding it or not, a jump kicks off it. Near the ground it is left out, so a
## jump pressed a little before landing is an ordinary one.
func _feel_walls() -> void:
	var below: float = maxf(WALL_CLEAR, velocity.y * JUMP_BUFFER)
	if not ray(global_position - Vector2(0, 2), global_position + Vector2(0, below)).is_empty():
		_off_wall_left = 0.0
		return
	if stamina <= 0.0 or _regrab_left > 0.0:
		return
	for side: int in [facing, -facing]:
		if _wall_beside(side, WALL_NEAR):
			_off_wall_left = WALL_GRACE
			_off_wall = -side
			return


## W is jump and climb at once: pressed while pushing toward a wall it climbs, otherwise it jumps.
func _climb_press(wall: int) -> bool:
	return _jump_by_up and int(signf(want_dir)) == wall


## Falling against a wall while pushing into it grabs it, and it holds for as long as the player keeps
## pushing, and WALL_STICK longer: up and down climb, neither holds still.
func _climb(delta: float) -> void:
	if want_dash and _dash_rest <= 0.0:
		_let_go()
		_start_dash(-facing)
		return
	if _jump_left > 0.0 and not _climb_press(facing):
		_wall_jump(-facing)
		return
	_wall_stick = WALL_STICK if int(signf(want_dir)) == facing else _wall_stick - delta
	var climb: float = float(want_down) - float(want_up)
	stamina = maxf(0.0, stamina - delta / (CLIMB_TIME if climb != 0.0 else CLING_TIME))
	if stamina <= 0.0 or _wall_stick <= 0.0 or not _wall_beside():
		if stamina > 0.0 and _wall_beside():
			_off_wall_left = WALL_GRACE
			_off_wall = -facing
		_let_go()
		return
	if climb < 0.0 and _catch_ledge(1.0):
		return  # hanging now; going over the top takes a new press of up or jump
	_step_left -= delta
	if climb != 0.0 and _step_left <= 0.0:
		_step_left = STEP_EVERY
		_sound("grab", CLIMB_NOISE)
	velocity = Vector2(0, climb * CLIMB_SPEED)
	_slide_on_wall()
	if climb > 0.0 and not ray(global_position - Vector2(0, 2), global_position + Vector2(0, 1)).is_empty():
		state = State.MOVE
	sprite.speed_scale = 1.0
	if sprite.animation != &"hang_to_climb" or not sprite.is_playing():
		play(&"wall_cling" if climb == 0.0 else &"climb_up" if climb < 0.0 else &"climb_down")


## Dash, or jump while pushing away from the wall, leaps off; jump or up otherwise pulls up.
## Down climbs onto the wall while pushing toward it, and lets go otherwise. Down must be pressed anew to
## let go, since it is still held after dropping over an edge.
func _hang(delta: float) -> void:
	velocity = Vector2.ZERO
	_slide_on_wall()  # forgets the floor it dropped from
	if sprite.animation != &"hang_to_climb" or not sprite.is_playing():
		play(&"edge_hang")
	if want_dash and _dash_rest <= 0.0:
		_let_go()
		_start_dash(-facing)
	elif want_jump and want_dir * facing < 0.0:
		_leap(-facing, JUMP)
	elif want_down and int(signf(want_dir)) == facing and _wall_beside():
		state = State.CLIMB
		_wall_stick = WALL_STICK
		_once(&"hang_to_climb")
	elif want_down and not _down_before:
		_let_go()
	elif want_jump or (want_up and not _up_before):
		_start_pull()


func _wall_jump(away: int) -> void:
	stamina = maxf(0.0, stamina - WALL_JUMP_COST)
	_leap(away, WALL_JUMP)


func _leap(away: int, speed: float) -> void:
	_let_go()
	_off_wall_left = 0.0
	_jump_left = 0.0
	_leap_left = LEAP_TIME
	face(away)
	velocity = Vector2(away * SPEED, speed)
	_sound("jump", JUMP_NOISE)


func _start_pull() -> void:
	_jump_left = 0.0
	state = State.PULL_UP
	_pull_clock = 0.0
	_pull_from = global_position
	_once(&"pull_up")
	_sound("grab", CLIMB_NOISE)


## Straight up first, then over, so the body never passes through the corner.
func _pull(delta: float) -> void:
	velocity = Vector2.ZERO
	_pull_clock += delta / PULL_TIME
	global_position = Vector2(
			lerpf(_pull_from.x, _pull_to.x, clampf(_pull_clock * 2.0 - 1.0, 0.0, 1.0)),
			lerpf(_pull_from.y, _pull_to.y, clampf(_pull_clock * 2.0, 0.0, 1.0)))
	if _pull_clock >= 1.0:
		state = State.MOVE


func _let_go() -> void:
	state = State.MOVE
	sprite.speed_scale = 1.0
	_regrab_left = REGRAB


## Moves without looking for a floor: the seams between a wall's tiles would pass for one.
func _slide_on_wall() -> void:
	motion_mode = MOTION_MODE_FLOATING
	move_and_slide()
	motion_mode = MOTION_MODE_GROUNDED


func _clear_below() -> bool:
	return ray(global_position - Vector2(0, 2), global_position + Vector2(0, WALL_CLEAR)).is_empty()


func _wall_beside(side: int = facing, gap: float = 3.0) -> bool:
	var reach := Vector2(side * (body_size.x / 2.0 + gap), 0)
	for height: float in [4.0, 13.0]:
		var from: Vector2 = global_position - Vector2(0, height)
		if ray(from, from + reach).is_empty():
			return false
	return true


## Hangs from the ledge in front if the hands are level with it and there is room to stand on top.
## `above` is how far over the hands the ledge may be: a jump snaps up to it, a climb arrives at it.
func _catch_ledge(above: float = 5.0) -> bool:
	var half: float = body_size.x / 2.0
	var over: float = global_position.x + facing * (half + 2.0)
	var hands: float = global_position.y - HANDS
	var top: Dictionary = ray(Vector2(over, hands - above), Vector2(over, hands + 5.0))
	if top.is_empty() or (top["normal"] as Vector2).y > -0.5:
		return false
	var ledge: float = (top["position"] as Vector2).y
	var middle := Vector2(global_position.x, ledge + 4.0)
	var wall: Dictionary = ray(middle, middle + Vector2(facing * (half + 4.0), 0))
	if wall.is_empty():
		return false
	return _grab(Vector2((wall["position"] as Vector2).x, ledge))


## Sneaking, or holding down, past the end of a platform turns around and hangs from it instead of falling.
func _hang_over_edge() -> void:
	if want_dir == 0.0 or not ray(global_position - Vector2(0, 2), global_position + Vector2(0, 4)).is_empty():
		return
	var out: int = int(signf(want_dir))
	var below: Vector2 = global_position + Vector2(0, 4)
	var side: Dictionary = ray(below, below - Vector2(out * (body_size.x / 2.0 + 2.0), 0))
	if side.is_empty():
		return
	var from: Vector2 = global_position
	face(-out)
	if _grab(Vector2((side["position"] as Vector2).x, global_position.y)):
		_start_lower(from)
	else:
		face(out)


## Climbs down from standing into the hang `_grab` just set up.
func _start_lower(from: Vector2) -> void:
	state = State.LOWER
	_pull_clock = 0.0
	_pull_from = from
	_hang_at = global_position
	global_position = from
	_once(&"edge_drop")


## Over the edge first, then down: a pull up in reverse.
func _lower(delta: float) -> void:
	velocity = Vector2.ZERO
	_pull_clock += delta / LOWER_TIME
	global_position = Vector2(
			lerpf(_pull_from.x, _hang_at.x, clampf(_pull_clock * 2.0, 0.0, 1.0)),
			lerpf(_pull_from.y, _hang_at.y, clampf(_pull_clock * 2.0 - 1.0, 0.0, 1.0)))
	if _pull_clock >= 1.0:
		state = State.HANG


## `corner` is the edge of the ledge; the player is facing it.
func _grab(corner: Vector2) -> bool:
	var half: float = body_size.x / 2.0
	var hang_at := Vector2(corner.x - facing * half, corner.y + HANDS)
	var stand_at := Vector2(corner.x + facing * (half + 1.0), corner.y)
	# the extra 6 px keeps a one-tile step from counting as a ledge
	if not _fits(stand_at) or not _fits(hang_at) or not _fits(hang_at + Vector2(0, 6)):
		return false
	global_position = hang_at
	velocity = Vector2.ZERO
	if not sneaking:
		_sound("grab")  # hanging is silent to enemies
	sneaking = false
	_pull_to = stand_at
	sprite.speed_scale = 1.0
	if state == State.CLIMB:
		sprite.play_backwards(&"hang_to_climb")
	else:
		play(&"edge_hang")
	state = State.HANG
	_air_dash = true
	return true


## Is there room for the body with its feet here?
func _fits(feet: Vector2) -> bool:
	var rect := RectangleShape2D.new()
	rect.size = body_size - Vector2(1, 1)
	var query := PhysicsShapeQueryParameters2D.new()
	query.shape = rect
	query.transform = Transform2D(0.0, feet - Vector2(0, body_size.y / 2.0))
	query.collision_mask = 1
	return get_world_2d().direct_space_state.intersect_shape(query, 1).is_empty()


func _blade() -> Rect2:
	return HB.box(global_position, facing, 2, -22, 26, 22)


func _swing() -> void:
	# noise comes after the hit, so the swing itself never spoils a sneak attack
	if _strike(_blade(), CHARGE_DAMAGE[_power], CHARGE_SNEAK[_power]):
		_sound("heavy_hit" if _power == 2 else "hit", HIT_NOISE)
	elif not _swung:
		_sound("swing", SWING_NOISE)
	_swung = true


## Hurts each enemy in reach once per attack; `sneak_damage` is for one that has noticed nothing.
func _strike(reach: Rect2, damage: int, sneak_damage: int) -> bool:
	var landed: bool = false
	for node: Node in get_tree().get_nodes_in_group(&"enemies"):
		var enemy: Enemy = node
		if enemy.get_instance_id() not in _struck and reach.intersects(enemy.hurtbox()):
			if enemy.take_hit(sneak_damage if enemy.is_unaware() else damage, global_position.x):
				_struck.append(enemy.get_instance_id())
				landed = true
	return landed
