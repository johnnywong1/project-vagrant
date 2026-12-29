## Goblin: walks at you and rips its dagger upward when close.
class_name Goblin
extends Actor

const SPEED := 34.0

var target: Player
var ai_on: bool = true
var attacking: bool = false
var _cooldown: float = 0.5
var _has_hit: bool = false


func _init() -> void:
	setup("goblin", Vector2(12, 18), 2)


func _physics_process(delta: float) -> void:
	tick(delta)
	_cooldown -= delta
	if dead:
		velocity.x = 0.0
		move_and_slide()
		return
	if in_control():
		velocity.x = 0.0
		if ai_on and is_instance_valid(target) and not target.dead:
			_think()
	else:
		attacking = false
	move_and_slide()
	if not attacking:
		play(&"walk" if absf(velocity.x) > 2.0 else &"idle")


func _think() -> void:
	var to: Vector2 = target.global_position - global_position
	if attacking:
		if sprite.frame in [1, 2] and not _has_hit:
			if HB.box(global_position, facing, 2, -22, 22, 22).intersects(target.hurtbox()):
				_has_hit = target.take_hit(1, global_position.x)
		if not sprite.is_playing():
			attacking = false
			_cooldown = 1.0
	elif absf(to.y) < 20.0 and absf(to.x) < 120.0:
		face(int(signf(to.x)))
		if absf(to.x) > 22.0:
			velocity.x = SPEED * facing
		elif _cooldown <= 0.0:
			attacking = true
			_has_hit = false
			sprite.play(&"attack")
