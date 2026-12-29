## The player: run, jump and swing. Reads the input map unless `scripted` is set (tests).
class_name Player
extends Actor

const SPEED := 80.0
const JUMP := -230.0
const HIT_FRAMES: Array[int] = [1, 2]

var scripted: bool = false
var want_dir: float = 0.0
var want_jump: bool = false
var want_attack: bool = false
var attacking: bool = false
var _struck: Array[int] = []


func _init() -> void:
	setup("warrior", Vector2(10, 18), 5)


func _physics_process(delta: float) -> void:
	tick(delta)
	if not scripted:
		want_dir = Input.get_axis("move_left", "move_right")
		want_jump = Input.is_action_just_pressed("jump")
		want_attack = Input.is_action_just_pressed("attack")
	if dead:
		velocity.x = 0.0
		move_and_slide()
		return
	if in_control():
		velocity.x = want_dir * SPEED * (0.35 if attacking else 1.0)
	if want_jump and is_on_floor():
		velocity.y = JUMP
	if want_attack and not attacking:
		attacking = true
		_struck.clear()
		sprite.play(&"attack")
	want_jump = false
	want_attack = false
	move_and_slide()
	if want_dir != 0.0 and not attacking:
		face(int(signf(want_dir)))
	if attacking:
		if sprite.frame in HIT_FRAMES:
			_swing()
		if not sprite.is_playing():
			attacking = false
	if not attacking:
		play(&"walk" if absf(velocity.x) > 5.0 and is_on_floor() else &"idle")


func _swing() -> void:
	var reach: Rect2 = HB.box(global_position, facing, 2, -22, 26, 22)
	for node: Node in get_tree().get_nodes_in_group(&"enemies"):
		var enemy: Actor = node
		if enemy.get_instance_id() not in _struck and reach.intersects(enemy.hurtbox()):
			if enemy.take_hit(1, global_position.x):
				_struck.append(enemy.get_instance_id())
