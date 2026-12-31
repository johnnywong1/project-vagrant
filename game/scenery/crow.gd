## A crow on a roof or a grave. It pecks and looks about, and flies off when the player comes close
## without sneaking. Scenery only: it makes no noise and enemies ignore it.
class_name Crow
extends Sprite2D

const SCARE := 56.0
const SNEAK_SCARE := 14.0
const FRAME_TIME := 0.09

var player: Player
var _flying: bool = false
var _speed: Vector2
var _clock: float = 0.0


func _ready() -> void:
	texture = load("res://art/village/crow.png")
	hframes = 4
	vframes = 2
	centered = false
	offset = Vector2(-8, -12)  # the position is between its feet
	flip_h = randf() < 0.5


func _process(delta: float) -> void:
	_clock -= delta
	if _flying:
		position += _speed * delta
		_speed.y = maxf(-70.0, _speed.y - 60.0 * delta)
		if _clock <= 0.0:
			_clock = FRAME_TIME
			frame = 4 + (frame + 1) % 4
		if position.y < -40.0:
			queue_free()
		return
	if _clock <= 0.0:
		_clock = randf_range(0.2, 1.6)
		frame = randi_range(0, 3)
		if randf() < 0.15:
			flip_h = not flip_h
	if player != null and global_position.distance_to(player.global_position) < (SNEAK_SCARE if player.sneaking else SCARE):
		_flying = true
		var away: float = signf(global_position.x - player.global_position.x)
		_speed = Vector2((away if away != 0.0 else 1.0) * randf_range(60, 90), randf_range(-40, -20))
		flip_h = _speed.x < 0.0
		z_index = 2
