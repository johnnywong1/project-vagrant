## Everything around the playable tiles: parallax layers behind, dark shapes in front, light and weather.
## `Level` creates it and passes the level's "scene" ("village" or "castle") and "front" list.
## Distances: 0 is stuck to the screen, 1 moves with the level, above 1 is nearer than the player.
class_name Scenery
extends Node2D

## Village layers from far to near: art, distance, how far it drifts by itself in px/s.
const VILLAGE_LAYERS: Array[Array] = [["far_sky", 0.0, 0.0], ["far_clouds", 0.05, -3.0], ["far_hills", 0.15, 0.0],
		["far_roofs", 0.35, 0.0], ["far_near", 0.6, 0.0]]
const LIFT := 0.35       # how much the distant layers move up and down with the camera
const HORIZON := -20.0   # the level's ground hides this much of their lower edge
const FRONT := 1.25
const SEEN_THROUGH := 0.3
const VIEW := Vector2(384, 216)

## The light the lamps have to beat, along the way: dusk where you start, night at the castle gate.
const VILLAGE_AMBIENT: Array[Color] = [Color(0.8, 0.68, 0.72), Color(0.66, 0.6, 0.74), Color(0.5, 0.52, 0.7)]
const CASTLE_AMBIENT := Color(0.62, 0.61, 0.7)
const CASTLE_WALL := 0.8  # the back wall lies this deep behind the pillars

var size_px: Vector2
var _ambient := CanvasModulate.new()
var _palette: ShaderMaterial
var _front: Array[Sprite2D] = []


func build(scene: String, size: Vector2i, front: Array) -> void:
	size_px = size
	add_child(_ambient)
	_ambient.color = CASTLE_AMBIENT if scene == "castle" else VILLAGE_AMBIENT[0]
	if scene == "village":
		_village()
	else:
		_castle()
	for spec: Dictionary in front:
		_add_front(spec)


func _village() -> void:
	_palette = ShaderMaterial.new()
	_palette.shader = load("res://game/scenery/palette.gdshader")
	_palette.set_shader_parameter(&"palette", load("res://art/village/palette.png"))
	for spec: Array in VILLAGE_LAYERS:
		var picture := Sprite2D.new()
		picture.texture = load(LitArt.VILLAGE % spec[0])
		picture.centered = false
		picture.material = _palette
		var distance: float = spec[1]
		var drift: float = spec[2]
		var layer: Parallax2D = _layer(distance, LIFT if distance > 0.0 else 0.0, -10)
		if distance > 0.0:
			picture.position.y = (size_px.y - VIEW.y) * LIFT + HORIZON
		if drift != 0.0:
			layer.repeat_size.x = picture.texture.get_width()
			layer.repeat_times = 3
			layer.autoscroll.x = drift
		layer.add_child(picture)
	_mist(-1, 0.3, 9.0)
	_mist(2, 0.14, -14.0)
	add_child(_particles(Rect2(size_px.x / 2.0, 40, size_px.x / 2.0, 60), 46, 9.0, Vector2(-10, 9), Color("6b4a2c"), 2))
	add_child(_particles(Rect2(size_px.x / 2.0, 170, size_px.x / 2.0, 24), 26, 5.0, Vector2(3, -2), Color(1.6, 1.5, 0.6), 1))


func _castle() -> void:
	var layer: Parallax2D = _layer(CASTLE_WALL, 1.0, -10)
	var wall := Sprite2D.new()
	wall.texture = LitArt.texture("res://art/zone/backdrop_wall_128.png")
	wall.texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED
	wall.region_enabled = true
	wall.region_rect = Rect2(Vector2.ZERO, size_px)
	wall.centered = false
	wall.light_mask = FlickerLight.ACTION | FlickerLight.WALL
	layer.add_child(wall)
	for x: int in [118, 330, 520]:
		var window := Sprite2D.new()
		window.texture = LitArt.texture("res://art/zone/prop_window.png")
		window.centered = false
		window.position = Vector2(x, 64)
		window.light_mask = FlickerLight.WALL
		layer.add_child(window)
		for i: int in 2:                                # moonlight falling in, in two flat steps
			var beam := Polygon2D.new()
			var in_: float = i * 5.0
			beam.polygon = PackedVector2Array([Vector2(x + 5 + in_, 70), Vector2(x + 23 - in_, 70),
					Vector2(x + 78 - in_ * 2.0, 192), Vector2(x + 34 + in_ * 2.0, 192)])
			beam.color = Color(0.5, 0.62, 0.78, 0.07)
			beam.material = _unlit()
			layer.add_child(beam)
	add_child(_particles(Rect2(size_px.x / 2.0, 120, size_px.x / 2.0, 70), 40, 7.0, Vector2(2, -3), Color(0.8, 0.8, 0.85, 0.5), 1))


func _layer(distance: float, lift: float, order: int) -> Parallax2D:
	var layer := Parallax2D.new()
	layer.scroll_scale = Vector2(distance, lift)
	layer.z_index = order
	add_child(layer)
	return layer


## Shapes between the player and the screen: {"art": ..., "at": [x, y]} with x in the layer's own pixels.
## "hang": true ties the top of the art to the top of the screen instead.
func _add_front(spec: Dictionary) -> void:
	var hangs: bool = spec.get("hang", false)
	var shape := Sprite2D.new()
	shape.texture = LitArt.texture(LitArt.prop_path(spec["art"]))
	shape.centered = false
	shape.position = Vector2(spec["at"][0], spec["at"][1])
	if not hangs:
		shape.position.y -= shape.texture.get_height()
	shape.material = _unlit()
	var tone: float = spec.get("tone", 1.0)
	shape.self_modulate = Color(tone, tone, tone)
	_layer(FRONT, 0.0 if hangs else 1.0, 3).add_child(shape)
	_front.append(shape)


func _process(delta: float) -> void:
	var camera: Camera2D = get_viewport().get_camera_2d()
	if camera == null:
		return
	if _palette != null:
		var along: float = clampf((camera.get_screen_center_position().x - VIEW.x / 2.0) / maxf(1.0, size_px.x - VIEW.x), 0.0, 1.0)
		set_hour(along * (VILLAGE_AMBIENT.size() - 1))
	for shape: Sprite2D in _front:
		var area: Rect2 = shape.get_global_transform() * shape.get_rect()
		var goal: float = SEEN_THROUGH if _hides_someone(area) else 1.0
		shape.modulate.a = move_toward(shape.modulate.a, goal, delta * 4.0)


## 0 is dusk, 1 nightfall, 2 night: changes the palette of the distance and the light on everything else.
func set_hour(hour: float) -> void:
	hour = snappedf(hour, 0.02)
	_palette.set_shader_parameter(&"hour", hour)
	var from: int = clampi(int(hour), 0, VILLAGE_AMBIENT.size() - 1)
	var to: int = mini(from + 1, VILLAGE_AMBIENT.size() - 1)
	_ambient.color = VILLAGE_AMBIENT[from].lerp(VILLAGE_AMBIENT[to], hour - from)


func _hides_someone(area: Rect2) -> bool:
	for node: Node in get_tree().get_nodes_in_group(&"casts_shadow"):
		if area.intersects((node as Actor).hurtbox().grow(4)):
			return true
	return false


func _mist(order: int, alpha: float, drift: float) -> void:
	var layer: Parallax2D = _layer(1.0, 1.0, order)
	var strip := Sprite2D.new()
	strip.texture = load("res://art/village/mist.png")
	strip.centered = false
	strip.position.y = size_px.y - 48 - 34
	strip.modulate.a = alpha
	layer.repeat_size.x = strip.texture.get_width()
	layer.repeat_times = 4
	layer.autoscroll.x = drift
	layer.add_child(strip)


## Slow specks in the air: leaves, fireflies, dust. CPU particles, the safe kind in a browser.
func _particles(area: Rect2, count: int, life: float, drift: Vector2, color: Color, size: int) -> CPUParticles2D:
	var specks := CPUParticles2D.new()
	specks.amount = count
	specks.lifetime = life
	specks.preprocess = life
	specks.position = area.position
	specks.emission_shape = CPUParticles2D.EMISSION_SHAPE_RECTANGLE
	specks.emission_rect_extents = area.size
	specks.direction = drift.normalized()
	specks.spread = 40.0
	specks.gravity = Vector2.ZERO
	specks.initial_velocity_min = drift.length() * 0.5
	specks.initial_velocity_max = drift.length() * 1.5
	specks.scale_amount_min = size
	specks.scale_amount_max = size
	specks.color = color
	var fade := Gradient.new()
	fade.interpolation_mode = Gradient.GRADIENT_INTERPOLATE_CONSTANT
	fade.offsets = PackedFloat32Array([0.0, 0.15, 0.85])
	fade.colors = PackedColorArray([Color(1, 1, 1, 0.4), Color.WHITE, Color(1, 1, 1, 0.4)])
	specks.color_ramp = fade
	specks.z_index = 1
	return specks


static func smoke(at: Vector2) -> CPUParticles2D:
	var puffs := CPUParticles2D.new()
	puffs.position = at
	puffs.amount = 9
	puffs.lifetime = 4.0
	puffs.preprocess = 4.0
	puffs.direction = Vector2(0.45, -1)
	puffs.spread = 9.0
	puffs.gravity = Vector2(3, 0)
	puffs.initial_velocity_min = 9.0
	puffs.initial_velocity_max = 13.0
	puffs.scale_amount_min = 3.0
	puffs.scale_amount_max = 5.0
	puffs.color = Color(0.36, 0.33, 0.4)
	var fade := Gradient.new()
	fade.interpolation_mode = Gradient.GRADIENT_INTERPOLATE_CONSTANT
	fade.offsets = PackedFloat32Array([0.0, 0.3, 0.6, 0.85])
	fade.colors = PackedColorArray([Color(1, 1, 1, 0.55), Color(1, 1, 1, 0.38), Color(1, 1, 1, 0.22), Color(1, 1, 1, 0.1)])
	puffs.color_ramp = fade
	return puffs


static func _unlit() -> CanvasItemMaterial:
	var flat := CanvasItemMaterial.new()
	flat.light_mode = CanvasItemMaterial.LIGHT_MODE_UNSHADED
	return flat


static func sway(hangs: bool, reach: float) -> ShaderMaterial:
	var wind := ShaderMaterial.new()
	wind.shader = load("res://game/scenery/sway.gdshader")
	wind.set_shader_parameter(&"hangs", hangs)
	wind.set_shader_parameter(&"reach", reach)
	return wind
