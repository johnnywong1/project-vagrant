## A small upright bar behind the player's back. Shows only while stamina is not full.
class_name StaminaBar
extends Node2D

const HEIGHT := 16

var player: Player


func _ready() -> void:
	z_index = 5
	var bright := CanvasItemMaterial.new()
	bright.light_mode = CanvasItemMaterial.LIGHT_MODE_UNSHADED
	material = bright


func _process(_delta: float) -> void:
	visible = player.stamina < 1.0 and not player.dead
	queue_redraw()


func _draw() -> void:
	var left: float = -14.0 if player.facing > 0 else 10.0
	var fill: int = ceili(player.stamina * HEIGHT)
	draw_rect(Rect2(left, -20, 4, HEIGHT + 2), Color("120e18"))
	draw_rect(Rect2(left + 1, -19, 2, HEIGHT), Color("2c2432"))
	draw_rect(Rect2(left + 1, -19 + HEIGHT - fill, 2, fill),
			Color("c8a040") if player.stamina > 0.3 else Color("a8362e"))
