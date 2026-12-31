## Goblin: patrols, sometimes dozes off standing, and once it sees you walks at you and rips its dagger upward when close.
class_name Goblin
extends Enemy

const SPEED := 34.0

var attacking: bool = false
var _cooldown: float = 0.5
var _has_hit: bool = false


func _init() -> void:
	setup("goblin", Vector2(12, 18), 2)
	awake_for = Vector2(5.0, 25.0)


func _physics_process(delta: float) -> void:
	tick(delta)
	_cooldown -= delta
	if dead:
		velocity.x = 0.0
		move_and_slide()
		return
	if in_control():
		velocity.x = 0.0
		if ai_on and is_instance_valid(target):
			if attacking or aware(delta):
				_think()
			else:
				velocity.x = roam(delta)
	else:
		attacking = false
	move_and_slide()
	if asleep:
		play(&"idle")
		sprite.pause()  # asleep on its feet: held still
	elif not attacking:
		play(&"walk" if absf(velocity.x) > 2.0 else &"idle")


func attack_box() -> Rect2:
	return HB.box(global_position, facing, 2, -22, 22, 22)


func strike_in() -> float:
	return time_to_frame(1) if attacking and sprite.frame < 3 and not _has_hit else INF


func parried(from_x: float, stun: float = PARRY_STUN) -> void:
	attacking = false
	_cooldown = 1.0
	super(from_x, stun)


func _think() -> void:
	var to: Vector2 = target.global_position - global_position
	if attacking:
		if sprite.frame in [1, 2] and not _has_hit:
			if attack_box().intersects(target.hurtbox()):
				_has_hit = target.take_hit(1, global_position.x)
		if not sprite.is_playing():
			attacking = false
			_cooldown = 1.0
	elif absf(to.y) < 20.0:
		face(int(signf(to.x)))
		if absf(to.x) > 22.0:
			velocity.x = SPEED * facing
		elif _cooldown <= 0.0:
			attacking = true
			_has_hit = false
			sprite.play(&"attack")
