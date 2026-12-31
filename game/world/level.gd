## Builds a level from a JSON file: tile art, props, lamps, solid ground, spawn points and doors.
## What lies behind and in front of the tiles is `Scenery` (game/scenery/).
## Legend: # cobble, D dwarf block, G grass, d dirt, W planks, S street, X crate, | wall nobody sees,
## . air, P player, g goblin, w wolf.
## Optional keys:
##   "scene": "castle" (default) or "village"
##   "props": [{"art": "torch", "at": [x, y]}], pixels of the top left corner, behind the tiles.
##            "foot": [x, y] instead of "at" gives the bottom left corner. "smoke" and "lights" are points in the art.
##   "front": shapes in front of the player, see Scenery
##   "crows": [[x, y]], where each stands
##   "doors": [{"at": [x, y], "to": "test_hall"}]: the ground in the middle of a door, and the level it leads to.
##            "auto": true enters by walking up to it. "out": which way you face coming out. "hint": the word after [E].
##            Coming from a level puts you in the door that leads back to it. See Doors.
class_name Level
extends Node2D

const TILE := 16
const TILES := {"#": "castle_cobble", "D": "dwarf_block", "G": "dirt", "d": "dirt", "W": "wood_planks", "S": "street"}
const CRATE := "X"
const UNSEEN := "|"

const ZONE := "res://art/zone/%s.png"
const FIRE := Color(1.0, 0.66, 0.36)
const WINDOW := Color(1.0, 0.62, 0.3)
## Props that move in the wind: how far in pixels. All of these hang from their top edge.
const SWAYS := {"sign_mug": 1.0, "sign_anvil": 1.0, "sign_loaf": 1.0, "banner": 1.6, "laundry": 1.6}
const EDGE := 4.0  # lamps reach this far into the tiles before the shadow begins

var size_px: Vector2i
var spawns: Dictionary = {}  # letter -> Array of feet positions
var doors: Array = []
var scenery: Scenery
var crows: Array[Crow] = []
var _grass_wind: ShaderMaterial


func load_level(path: String) -> void:
	var data: Dictionary = Game.load_json(path)
	var rows: Array = data["rows"]
	var first: String = rows[0]
	size_px = Vector2i(first.length() * TILE, rows.size() * TILE)
	doors = data.get("doors", [])
	_grass_wind = Scenery.sway(false, 1.3)
	scenery = Scenery.new()
	add_child(scenery)
	scenery.build(data.get("scene", "castle"), size_px, data.get("front", []))
	var props: Array = data.get("props", [])
	for prop: Dictionary in props:
		_add_prop(prop)
	for at: Array in data.get("crows", []):
		var crow := Crow.new()
		crow.position = Vector2(at[0], at[1])
		add_child(crow)
		crows.append(crow)
	var ground := StaticBody2D.new()
	ground.collision_layer = 1
	add_child(ground)
	for y: int in rows.size():
		var line: String = rows[y]
		var run_start: int = -1
		for x: int in line.length() + 1:
			var mark: String = line[x] if x < line.length() else "."
			if is_solid(mark):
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
	for area: Rect2i in blocks(rows):
		_add_blocker(Rect2(area.position * TILE, area.size * TILE))


## The door whose middle is within `reach` px of these feet, or nothing.
func door_near(feet: Vector2, reach: float) -> Dictionary:
	for door: Dictionary in doors:
		if absf(feet.x - float(door["at"][0])) <= reach and absf(feet.y - float(door["at"][1])) <= 8.0:
			return door
	return {}


static func is_solid(mark: String) -> bool:
	return TILES.has(mark) or mark == CRATE or mark == UNSEEN


## The solid tiles as few large rectangles, in tiles: what lamps can't shine through.
static func blocks(rows: Array) -> Array[Rect2i]:
	var found: Array[Rect2i] = []
	var open: Dictionary = {}  # Vector2i(first column, width) -> index in found, for runs that ended one row up
	for y: int in rows.size():
		var line: String = rows[y]
		var here: Dictionary = {}
		var start: int = -1
		for x: int in line.length() + 1:
			var solid: bool = x < line.length() and is_solid(line[x]) and line[x] != UNSEEN
			if solid and start < 0:
				start = x
			elif not solid and start >= 0:
				var run := Vector2i(start, x - start)
				if open.has(run):
					var i: int = open[run]
					found[i] = Rect2i(found[i].position, found[i].size + Vector2i(0, 1))
					here[run] = i
				else:
					found.append(Rect2i(start, y, x - start, 1))
					here[run] = found.size() - 1
				start = -1
		open = here
	return found


## Which sides of a tile face open air: 1 up + 2 right + 4 down + 8 left. Outside the level counts as solid.
static func open_sides(rows: Array, cell: Vector2i) -> int:
	var sides: Array[Vector2i] = [Vector2i.UP, Vector2i.RIGHT, Vector2i.DOWN, Vector2i.LEFT]
	var mask: int = 0
	for i: int in sides.size():
		var at: Vector2i = cell + sides[i]
		if at.y < 0 or at.y >= rows.size():
			continue
		var line: String = rows[at.y]
		if at.x >= 0 and at.x < line.length() and not is_solid(line[at.x]):
			mask |= 1 << i
	return mask


## Each material is one 64 px painting cut 4x4, so neighbours differ; an edge overlay goes on top.
func _add_tile(rows: Array, cell: Vector2i, mark: String) -> void:
	if mark == UNSEEN:
		return
	if mark == CRATE:
		_add_sprite(LitArt.prop_path("crate"), Vector2(cell * TILE))
		return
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
		_add_piece("grass_tufts", Rect2((pick / 10 % 6) * TILE, 0, TILE, 8), at - Vector2(0, 7)).material = _grass_wind


func _add_piece(art: String, region: Rect2, at: Vector2) -> Sprite2D:
	var sprite: Sprite2D = _add_sprite(ZONE % art, at)
	sprite.region_enabled = true
	sprite.region_rect = region
	return sprite


func _add_sprite(path: String, at: Vector2) -> Sprite2D:
	var sprite := Sprite2D.new()
	sprite.texture = LitArt.texture(path)
	sprite.centered = false
	sprite.position = at
	add_child(sprite)
	return sprite


## Props stand behind the action, so the wall lights reach them and actors throw shadows on them.
func _add_prop(prop: Dictionary) -> void:
	var art: String = prop["art"]
	var path: String = LitArt.prop_path(art)
	var at: Vector2
	if prop.has("foot"):
		at = Vector2(prop["foot"][0], float(prop["foot"][1]) - LitArt.texture(path).get_height())
	else:
		at = Vector2(prop["at"][0], prop["at"][1])
	var sprite: Sprite2D = _add_sprite(path, at)
	sprite.light_mask = FlickerLight.WALL
	if SWAYS.has(art):
		var reach: float = SWAYS[art]
		sprite.material = Scenery.sway(true, reach)
	if art == "torch" or art == "lantern":  # the flame itself is never in the dark
		sprite.material = Scenery._unlit()
		var big: float = 1.0 if art == "torch" else 0.85
		add_child(FlickerLight.make(at + Vector2(5, 5), FIRE, 0.95, 2.3, big, big))
		add_child(_embers(at + Vector2(5, 3)))
	var glow: String = LitArt.VILLAGE % (art + "_glow")
	if ResourceLoader.exists(glow):  # lit window panes
		_add_sprite(glow, at).material = Scenery._unlit()
	for point: Array in prop.get("lights", []):
		var lamp: FlickerLight = FlickerLight.make(at + Vector2(point[0], point[1]), WINDOW, 0.55, 0.9, 0.6, 0.55)
		lamp.strength = 0.4
		add_child(lamp)
	if prop.has("smoke"):
		add_child(Scenery.smoke(at + Vector2(prop["smoke"][0], prop["smoke"][1])))


func _embers(at: Vector2) -> CPUParticles2D:
	var sparks := CPUParticles2D.new()
	sparks.position = at
	sparks.amount = 4
	sparks.lifetime = 1.4
	sparks.direction = Vector2.UP
	sparks.spread = 25.0
	sparks.gravity = Vector2(4, -8)
	sparks.initial_velocity_min = 6.0
	sparks.initial_velocity_max = 16.0
	sparks.color = Color("f2a848")
	sparks.material = Scenery._unlit()
	return sparks


## Slightly smaller than the tiles, so their lit edges show.
func _add_blocker(area: Rect2) -> void:
	area = area.grow(-EDGE)
	var outline := OccluderPolygon2D.new()
	outline.polygon = PackedVector2Array([area.position, Vector2(area.end.x, area.position.y), area.end, Vector2(area.position.x, area.end.y)])
	var blocker := LightOccluder2D.new()
	blocker.occluder = outline
	blocker.occluder_light_mask = FlickerLight.TILES
	add_child(blocker)


func _add_solid(body: StaticBody2D, area: Rect2) -> void:
	var rect := RectangleShape2D.new()
	rect.size = area.size
	var shape := CollisionShape2D.new()
	shape.shape = rect
	shape.position = area.get_center()
	body.add_child(shape)
