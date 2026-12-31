## The shadows of an actor: a dark patch on the ground under it, smaller the higher it is,
## and an outline that blocks lamps so it throws a shadow on the walls behind.
class_name BodyShadow
extends Node2D

const REACH := 72.0  # px: higher than this above the ground there is no patch

var actor: Actor
var _drop: float = 0.0


static func give(to: Actor) -> void:
	var shadow := BodyShadow.new()
	shadow.actor = to
	shadow.show_behind_parent = true
	to.add_child(shadow)


func _ready() -> void:
	var w: float = actor.body_size.x / 2.0
	var h: float = actor.body_size.y
	var outline := OccluderPolygon2D.new()
	outline.polygon = PackedVector2Array([Vector2(-w, -2), Vector2(-w - 1, -h * 0.5), Vector2(-w, -h - 4), Vector2(0, -h - 8),
			Vector2(w, -h - 4), Vector2(w + 1, -h * 0.5), Vector2(w, -2)])
	var blocker := LightOccluder2D.new()
	blocker.occluder = outline
	blocker.occluder_light_mask = FlickerLight.BODIES
	add_child(blocker)


func _physics_process(_delta: float) -> void:
	var feet: Vector2 = actor.global_position
	var hit: Dictionary = actor.ray(feet - Vector2(0, 2), feet + Vector2(0, REACH))
	var drop: float = REACH if hit.is_empty() else maxf(0.0, (hit["position"] as Vector2).y - feet.y)
	if drop != _drop or drop == 0.0:
		_drop = drop
		queue_redraw()


func _draw() -> void:
	if _drop >= REACH:
		return
	var near: float = 1.0 - _drop / REACH
	var half: float = roundf((actor.body_size.x / 2.0 + 3.0) * (0.4 + 0.6 * near))
	var dark := Color(0.02, 0.01, 0.04, 0.5 * near)
	draw_rect(Rect2(-half, _drop, half * 2.0, 1), dark)
	draw_rect(Rect2(-half + 2.0, _drop + 1.0, half * 2.0 - 4.0, 1), dark)
