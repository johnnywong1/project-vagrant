## A short burst where a blade is stopped. The colour tells what happened.
class_name ClashSpark
extends Node2D

const BLOCK := Color("c8b890")
const PERFECT := Color("fff4c0")
const PARRY := Color("ffb040")
const BROKEN := Color("a8362e")
const LIFE := 0.18

var color: Color = BLOCK
var _age: float = 0.0


func _ready() -> void:
	z_index = 6
	var bright := CanvasItemMaterial.new()
	bright.light_mode = CanvasItemMaterial.LIGHT_MODE_UNSHADED
	material = bright


func _process(delta: float) -> void:
	_age += delta
	if _age >= LIFE:
		queue_free()
	queue_redraw()


func _draw() -> void:
	var far: float = 3.0 + 7.0 * _age / LIFE
	var size: float = 1.0 if color == BLOCK or color == BROKEN else 2.0
	for way: Vector2 in [Vector2(1, 0), Vector2(-1, 0), Vector2(0, 1), Vector2(0, -1),
			Vector2(0.7, 0.7), Vector2(-0.7, 0.7), Vector2(0.7, -0.7), Vector2(-0.7, -0.7)]:
		draw_rect(Rect2((way * far).round(), Vector2(size, size)), color)
