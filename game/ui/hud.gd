## Hearts in the top left and a one-line reminder of the controls.
class_name Hud
extends Node2D

const HEART: Array[String] = [".XX.XX.", "XXXXXXX", "XXXXXXX", ".XXXXX.", "..XXX..", "...X..."]

var player: Player


func _process(_delta: float) -> void:
	queue_redraw()


func _draw() -> void:
	for i: int in player.max_hp:
		var color := Color("a8362e") if i < player.hp else Color("2c2432")
		for y: int in HEART.size():
			for x: int in HEART[y].length():
				if HEART[y][x] == "X":
					draw_rect(Rect2(6 + i * 10 + x, 6 + y, 1, 1), color)
	draw_string(ThemeDB.fallback_font, Vector2(6, 210), "A/D move  SHIFT sneak  SPC jump  L dash  W climb  S hang  J attack  S+J slam  K block  R restart",
			HORIZONTAL_ALIGNMENT_LEFT, -1, 8, Color(0.77, 0.72, 0.6, 0.8))
