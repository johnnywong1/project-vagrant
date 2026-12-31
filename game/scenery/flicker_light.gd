## A lamp or fire: one light for the action and one for the walls behind it, flickering in a few hard steps.
## Tiles block both. Actors only block the wall one, so they throw shadows on the wall but not on themselves.
class_name FlickerLight
extends Node2D

## Light layers. Houses, pillars and back walls are on WALL; everything else is on the default layer.
const ACTION := 1
const WALL := 2
## What each kind of blocker blocks. Godot only draws a shadow on something whose light mask also matches
## the shadow mask, so blockers use the same two bits as the lights, not bits of their own.
const TILES := ACTION | WALL
const BODIES := WALL

const STEPS: Array[float] = [1.0, 0.94, 1.0, 0.86, 0.97, 0.9, 1.0, 0.8, 0.95]
const STEP_TIME := 0.13

static var _glow_texture: GradientTexture2D

var strength: float = 1.0       # scales the flicker: 0 is a steady light
var _lights: Array[PointLight2D] = []
var _energies: Array[float] = []
var _clock: float = 0.0
var _step: int = 0


static func make(at: Vector2, color: Color, action: float, wall: float, size: float, wall_size: float) -> FlickerLight:
	var lamp := FlickerLight.new()
	lamp.position = at
	lamp._add(color, action, size, ACTION)
	lamp._add(color, wall, wall_size, WALL)
	lamp._step = absi(int(at.x)) % STEPS.size()  # neighbours don't flicker together
	return lamp


func _add(color: Color, energy: float, size: float, layer: int) -> void:
	if energy <= 0.0:
		return
	var light := PointLight2D.new()
	light.texture = glow()
	light.texture_scale = size
	light.color = color
	light.energy = energy
	light.height = 36.0
	light.range_item_cull_mask = layer
	light.shadow_enabled = true
	light.shadow_item_cull_mask = layer
	light.shadow_color = Color(0, 0, 0, 0.6)
	add_child(light)
	_lights.append(light)
	_energies.append(energy)


func _process(delta: float) -> void:
	_clock += delta
	if _clock < STEP_TIME:
		return
	_clock = 0.0
	_step = (_step + 1) % STEPS.size()
	for i: int in _lights.size():
		_lights[i].energy = _energies[i] * lerpf(1.0, STEPS[_step], strength)


## A round glow in hard steps, so the light looks drawn like the rest of the art.
static func glow() -> GradientTexture2D:
	if _glow_texture != null:
		return _glow_texture
	var steps := Gradient.new()
	steps.interpolation_mode = Gradient.GRADIENT_INTERPOLATE_CONSTANT
	steps.offsets = PackedFloat32Array([0.0, 0.2, 0.4, 0.6, 0.8, 0.98])
	steps.colors = PackedColorArray([Color(1, 1, 1), Color(0.75, 0.75, 0.75), Color(0.52, 0.52, 0.52),
			Color(0.32, 0.32, 0.32), Color(0.15, 0.15, 0.15), Color(0, 0, 0)])
	_glow_texture = GradientTexture2D.new()
	_glow_texture.gradient = steps
	_glow_texture.width = 224
	_glow_texture.height = 224
	_glow_texture.fill = GradientTexture2D.FILL_RADIAL
	_glow_texture.fill_from = Vector2(0.5, 0.5)
	_glow_texture.fill_to = Vector2(1.0, 0.5)
	return _glow_texture
