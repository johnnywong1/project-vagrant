## The mark over an enemy's head: ? when it has heard something, ! when it has seen the player.
class_name AwarenessMark
extends Node2D

const HEARD: Array[String] = [".XXX.", "X...X", "...X.", "..X..", ".....", "..X.."]
const SEEN: Array[String] = [".XX.", ".XX.", ".XX.", ".XX.", "....", ".XX."]

var enemy: Enemy


func _ready() -> void:
	z_index = 5
	var bright := CanvasItemMaterial.new()
	bright.light_mode = CanvasItemMaterial.LIGHT_MODE_UNSHADED
	material = bright


func _process(_delta: float) -> void:
	visible = not enemy.is_unaware() and not enemy.dead
	queue_redraw()


func _draw() -> void:
	var seen: bool = enemy.awareness == Enemy.Awareness.ALERT
	var glyph: Array[String] = SEEN if seen else HEARD
	var color := Color("ff5a48") if seen else Color("e0c060")
	var corner := Vector2(-glyph[0].length() / 2, -enemy.mark_height)
	for outline: bool in [true, false]:
		for y: int in glyph.size():
			for x: int in glyph[y].length():
				if glyph[y][x] == "X":
					var dot := Rect2(corner + Vector2(x, y), Vector2.ONE)
					draw_rect(dot.grow(1.0) if outline else dot, Color("120e18") if outline else color)
