## Builds a level from a JSON file: tile art, backdrop, props, torchlight, solid ground and spawn points.
## Legend: # cobble, D dwarf block, G grass, d dirt, W planks, . air, P player, g goblin, w wolf.
## Optional "props": [{"art": "torch", "at": [x, y]}], pixels of the top left corner, behind the tiles.
class_name Level
extends Node2D

const TILE := 16
const TILES := {"#": "castle_cobble", "D": "dwarf_block", "G": "dirt", "d": "dirt", "W": "wood_planks"}

const ZONE := "res://art/zone/%s.png"
## the darkness that torches push back; the HUD is on its own layer and stays bright
const AMBIENT := Color(0.66, 0.65, 0.72)
const TORCH := Color(1.0, 0.72, 0.42)
## what the bluish wall needs to look lit by fire
const TORCH_ON_WALL := Color(1.0, 0.6, 0.27)
## light layer of the back wall only: its stronger glow never burns out characters, props or tiles
const WALL_LAYER := 2

var size_px: Vector2i
var spawns: Dictionary = {}  # letter -> Array of feet positions
var _backdrop: Texture2D = preload("res://art/zone/backdrop_wall_128.png")


func load_level(path: String) -> void:
	var data: Dictionary = Game.load_json(path)
	var rows: Array = data["rows"]
	var props: Array = data.get("props", [])
	for prop: Dictionary in props:
		_add_prop(prop["art"], Vector2(prop["at"][0], prop["at"][1]))
	var dark := CanvasModulate.new()
	dark.color = AMBIENT
	add_child(dark)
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
				_add_tile(rows, Vector2i(x, y), mark)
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
	light_mask |= WALL_LAYER
	texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED
	queue_redraw()


func _draw() -> void:
	draw_texture_rect(_backdrop, Rect2(Vector2.ZERO, size_px), true)


## Which sides of a tile face open air: 1 up + 2 right + 4 down + 8 left. Outside the level counts as solid.
static func open_sides(rows: Array, cell: Vector2i) -> int:
	var sides: Array[Vector2i] = [Vector2i.UP, Vector2i.RIGHT, Vector2i.DOWN, Vector2i.LEFT]
	var mask: int = 0
	for i: int in sides.size():
		var at: Vector2i = cell + sides[i]
		if at.y < 0 or at.y >= rows.size():
			continue
		var line: String = rows[at.y]
		if at.x >= 0 and at.x < line.length() and not TILES.has(line[at.x]):
			mask |= 1 << i
	return mask


## Each material is one 64 px painting cut 4x4, so neighbours differ; an edge overlay goes on top.
func _add_tile(rows: Array, cell: Vector2i, mark: String) -> void:
	var tile: String = TILES[mark]
	var at: Vector2 = Vector2(cell * TILE)
	var mask: int = open_sides(rows, cell)
	var pick: int = absi(hash(cell))
	_add_piece(tile + "_64", Rect2(Vector2(cell.x % 4, cell.y % 4) * TILE, Vector2(TILE, TILE)), at)
	if mark == "d":
		mask &= ~1  # only G grows grass
	if mask != 0:
		_add_piece("edges_" + tile, Rect2(Vector2(mask, pick % 4) * TILE, Vector2(TILE, TILE)), at)
	if mark == "G" and mask & 1 and pick % 10 < 7:
		_add_piece("grass_tufts", Rect2((pick / 10 % 6) * TILE, 0, TILE, 8), at - Vector2(0, 7))


func _add_piece(art: String, region: Rect2, at: Vector2) -> void:
	var sprite := Sprite2D.new()
	sprite.texture = load(ZONE % art)
	sprite.region_enabled = true
	sprite.region_rect = region
	sprite.centered = false
	sprite.position = at
	sprite.texture_repeat = CanvasItem.TEXTURE_REPEAT_DISABLED
	add_child(sprite)


func _add_prop(art: String, at: Vector2) -> void:
	var texture: Texture2D = load(ZONE % ("prop_" + art))
	_add_piece("prop_" + art, Rect2(Vector2.ZERO, texture.get_size()), at)
	if art == "torch":
		_add_light(at + Vector2(5, 5), TORCH, 0.6, 1.0, 1)
		_add_light(at + Vector2(5, 5), TORCH_ON_WALL, 2.8, 0.7, WALL_LAYER)


func _add_light(at: Vector2, color: Color, energy: float, size: float, layer: int) -> void:
	var light := PointLight2D.new()
	light.texture = _glow()
	light.texture_scale = size
	light.color = color
	light.energy = energy
	light.range_item_cull_mask = layer
	light.position = at
	add_child(light)


## A round glow in hard steps, so the light looks drawn like the rest of the art.
static func _glow() -> GradientTexture2D:
	var steps := Gradient.new()
	steps.interpolation_mode = Gradient.GRADIENT_INTERPOLATE_CONSTANT
	steps.offsets = PackedFloat32Array([0.0, 0.2, 0.4, 0.6, 0.8, 0.98])
	steps.colors = PackedColorArray([Color(1, 1, 1), Color(0.75, 0.75, 0.75), Color(0.52, 0.52, 0.52),
			Color(0.32, 0.32, 0.32), Color(0.15, 0.15, 0.15), Color(0, 0, 0)])
	var glow := GradientTexture2D.new()
	glow.gradient = steps
	glow.width = 224
	glow.height = 224
	glow.fill = GradientTexture2D.FILL_RADIAL
	glow.fill_from = Vector2(0.5, 0.5)
	glow.fill_to = Vector2(1.0, 0.5)
	return glow


func _add_solid(body: StaticBody2D, area: Rect2) -> void:
	var rect := RectangleShape2D.new()
	rect.size = area.size
	var shape := CollisionShape2D.new()
	shape.shape = rect
	shape.position = area.get_center()
	body.add_child(shape)
