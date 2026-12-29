## Title screen: the game's name, your warrior, and Enter to begin.
extends Node2D


func _ready() -> void:
	if Game.has_flag("--play-test"):
		_start.call_deferred()
		return
	var hero := AnimatedSprite2D.new()
	hero.sprite_frames = Game.frames_for("warrior")
	hero.position = Vector2(192, 120)
	hero.scale = Vector2(2, 2)
	add_child(hero)
	hero.play(&"idle")


func _draw() -> void:
	draw_rect(Rect2(0, 0, 384, 216), Color("18151a"))
	var font: Font = ThemeDB.fallback_font
	draw_string(font, Vector2(0, 56), "PROJECT VAGRANT", HORIZONTAL_ALIGNMENT_CENTER, 384, 24, Color("dcb454"))
	draw_string(font, Vector2(0, 176), "Press Enter or click to begin", HORIZONTAL_ALIGNMENT_CENTER, 384, 10, Color("c4b99c"))


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("ui_accept") or (event is InputEventMouseButton and event.pressed):
		_start()


func _start() -> void:
	get_tree().change_scene_to_file("res://game/world/world.tscn")
