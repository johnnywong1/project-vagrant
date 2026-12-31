## The bubble over a sleeping enemy: it swells and shrinks with each breath, holds a little skull
## (safe to kill) and lets a "z" drift off.
class_name SnoreBubble
extends Node2D

const SKULL: Array[String] = [".XXX.", "XXXXX", "X.X.X", "XXXXX", ".X.X."]
const Z: Array[String] = ["XXX", ".X.", "XXX"]
const BREATH := 2.4  # seconds for one snore
const DARK := Color("120e18")
const SKIN := Color("c6dbe8")
const BONE := Color("5a2430")

var enemy: Enemy
var _time: float = 0.0


func _ready() -> void:
	z_index = 5
	var bright := CanvasItemMaterial.new()
	bright.light_mode = CanvasItemMaterial.LIGHT_MODE_UNSHADED
	material = bright


func _process(delta: float) -> void:
	visible = enemy.asleep and not enemy.dead
	_time = _time + delta if visible else 0.0
	if visible:
		queue_redraw()


func _draw() -> void:
	var breath: float = fmod(_time, BREATH) / BREATH
	var radius: float = 5.0 + roundf(2.0 * sin(breath * PI))
	var side: float = enemy.facing
	var centre := Vector2(side * 9.0, -enemy.mark_height + 5.0).round()
	# the thread of the bubble, down toward the nose
	draw_rect(Rect2(Vector2(side * 4.0 - 1.0, centre.y + radius - 1.0), Vector2(2, 2)), SKIN)
	draw_circle(centre, radius + 1.0, DARK)
	draw_circle(centre, radius, SKIN)
	draw_rect(Rect2(centre + Vector2(-3, -radius + 1.0), Vector2(2, 1)), Color.WHITE)
	_glyph(SKULL, centre - Vector2(2, 2), BONE, false)
	var rise: float = fmod(_time, BREATH / 2.0) / (BREATH / 2.0)
	_glyph(Z, centre + Vector2(side * (6.0 + 4.0 * rise) - 1.0, -7.0 - 7.0 * rise).round(), Color(SKIN, 1.0 - rise), true)


func _glyph(rows: Array[String], corner: Vector2, color: Color, outlined: bool) -> void:
	for outline: bool in [true, false]:
		if outline and not outlined:
			continue
		for y: int in rows.size():
			for x: int in rows[y].length():
				if rows[y][x] == "X":
					var dot := Rect2(corner + Vector2(x, y), Vector2.ONE)
					draw_rect(dot.grow(1.0) if outline else dot, Color(DARK, color.a) if outline else color)
