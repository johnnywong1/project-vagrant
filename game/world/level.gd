## Builds a level from a JSON grid: tile art, solid ground and spawn points.
## Legend: # cobble, D dwarf block, G grass, d dirt, W planks, . air, P player, g goblin, w wolf.
class_name Level
extends Node2D

const TILE := 16
const TILES := {"#": "castle_cobble", "D": "dwarf_block", "G": "grass", "d": "dirt", "W": "wood_planks"}

var size_px: Vector2i
var spawns: Dictionary = {}  # letter -> Array of feet positions
var _backdrop: Texture2D = preload("res://art/tiles/lab_brick.png")


func load_level(path: String) -> void:
	var rows: Array = Game.load_json(path)["rows"]
	var first: String = rows[0]
	size_px = Vector2i(first.length() * TILE, rows.size() * TILE)
	var ground := StaticBody2D.new()
	ground.collision_layer = 1
	add_child(ground)
	for y: int in rows.size():
		var line: String = rows[y]
		var run_start: int = -1
		for x: int in line.length() + 1:
			var mark: String = line[x] if x < line.length() else "."
			if TILES.has(mark):
				_add_tile(TILES[mark], Vector2(x, y) * TILE)
				if run_start < 0:
					run_start = x
				continue
			if run_start >= 0:  # one collision box per run of solid tiles
				_add_solid(ground, Rect2(run_start * TILE, y * TILE, (x - run_start) * TILE, TILE))
				run_start = -1
			if mark != ".":
				if not spawns.has(mark):
					spawns[mark] = []
				spawns[mark].append(Vector2(x * TILE + TILE / 2.0, (y + 1) * TILE))
	texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED
	queue_redraw()


func _draw() -> void:
	draw_texture_rect(_backdrop, Rect2(Vector2.ZERO, size_px), true, Color(0.34, 0.31, 0.38))


func _add_tile(tile: String, at: Vector2) -> void:
	var sprite := Sprite2D.new()
	sprite.texture = load("res://art/tiles/%s.png" % tile)
	sprite.centered = false
	sprite.position = at
	sprite.texture_repeat = CanvasItem.TEXTURE_REPEAT_DISABLED
	add_child(sprite)


func _add_solid(body: StaticBody2D, area: Rect2) -> void:
	var rect := RectangleShape2D.new()
	rect.size = area.size
	var shape := CollisionShape2D.new()
	shape.shape = rect
	shape.position = area.get_center()
	body.add_child(shape)
