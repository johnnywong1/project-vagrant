## Hearts in the top left, buttons for the senses view and sound in the top right, and a short
## reminder of the controls.
class_name Hud
extends Node2D

const HEART: Array[String] = [".XX.XX.", "XXXXXXX", "XXXXXXX", ".XXXXX.", "..XXX..", "...X..."]

var player: Player
var senses: SensesView
var senses_button: Button
var sound_button: Button


func _ready() -> void:
	senses_button = _button(Vector2(264, 4), senses.toggle)
	sound_button = _button(Vector2(264, 18), GameAudio.toggle)


## Never takes the keyboard, and a click on it doesn't also swing the sword.
func _button(at: Vector2, pressed: Callable) -> Button:
	var button := Button.new()
	button.position = at
	button.size = Vector2(116, 12)
	button.focus_mode = Control.FOCUS_NONE
	button.add_theme_font_size_override(&"font_size", 8)
	for look: StringName in [&"normal", &"hover", &"pressed"]:
		var box := StyleBoxFlat.new()
		box.bg_color = Color("2c2432") if look == &"hover" else Color("18151ac0")
		button.add_theme_stylebox_override(look, box)
	button.pressed.connect(pressed)
	add_child(button)
	return button


func _process(_delta: float) -> void:
	queue_redraw()
	senses_button.text = "[V] Sight & sound: %s" % ("ON" if SensesView.shown else "off")
	sound_button.text = "[M] Audio: %s" % ("off" if GameAudio.muted else "ON")


func _draw() -> void:
	for i: int in player.max_hp:
		var color := Color("a8362e") if i < player.hp else Color("2c2432")
		for y: int in HEART.size():
			for x: int in HEART[y].length():
				if HEART[y][x] == "X":
					draw_rect(Rect2(6 + i * 10 + x, 6 + y, 1, 1), color)
	var lines: Array[String] = ["A/D move  SHIFT sprint  CTRL sneak  SPACE jump  L dash  W climb  S hang  R restart",
			"J attack, hold to charge  S+J slam  K block"]
	for i: int in lines.size():
		draw_string(ThemeDB.fallback_font, Vector2(6, 202 + i * 9), lines[i],
				HORIZONTAL_ALIGNMENT_LEFT, -1, 8, Color(0.77, 0.72, 0.6, 0.8))
