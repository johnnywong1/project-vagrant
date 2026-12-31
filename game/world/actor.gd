## Actor: anything with feet, health and a sprite sheet. The player and enemies build on it.
## The node's position is the point between the feet.
class_name Actor
extends CharacterBody2D

signal died(actor: Actor)

const GRAVITY := 700.0
const INVULNERABLE := 0.45
const STAGGER := 0.2

var sheet: String = ""
var body_size: Vector2 = Vector2(10, 18)
var max_hp: int = 3
var hp: int = 3
var facing: int = 1
var dead: bool = false
var sprite: AnimatedSprite2D
var _hurt_left: float = 0.0


func setup(sheet_name: String, size: Vector2, health: int) -> void:
	sheet = sheet_name
	body_size = size
	max_hp = health
	hp = health


func _ready() -> void:
	var rect := RectangleShape2D.new()
	rect.size = body_size
	var shape := CollisionShape2D.new()
	shape.shape = rect
	shape.position = Vector2(0, -body_size.y / 2.0)
	add_child(shape)
	collision_layer = 2  # actors pass through each other
	collision_mask = 1   # and stand on the level
	sprite = AnimatedSprite2D.new()
	sprite.sprite_frames = Game.frames_for(sheet)
	sprite.centered = false
	add_child(sprite)
	face(facing)
	sprite.play(&"idle")


func face(dir: int) -> void:
	if dir != 0:
		facing = dir
	var info: Dictionary = Game.sheets[sheet]
	var width: float = info["frame"][0]
	var anchor := Vector2(info["anchor"][0], info["anchor"][1])
	sprite.flip_h = facing < 0
	sprite.offset = Vector2(-anchor.x if facing > 0 else -(width - anchor.x), -anchor.y)


func play(anim: StringName) -> void:
	if sprite.animation != anim or not sprite.is_playing():
		sprite.play(anim)


func hurtbox() -> Rect2:
	return Rect2(global_position - Vector2(body_size.x / 2.0, body_size.y), body_size)


## What the level's solid ground does to a line; empty if nothing. A start inside a tile has normal zero.
func ray(from: Vector2, to: Vector2) -> Dictionary:
	var query := PhysicsRayQueryParameters2D.create(from, to, 1)
	query.hit_from_inside = true
	return get_world_2d().direct_space_state.intersect_ray(query)


func in_control() -> bool:
	return _hurt_left < INVULNERABLE - STAGGER


## Seconds until frame `first` of the playing animation, negative once it has begun.
func time_to_frame(first: int) -> float:
	var frames: SpriteFrames = sprite.sprite_frames
	var anim: StringName = sprite.animation
	var units: float = -frames.get_frame_duration(anim, sprite.frame) * sprite.frame_progress
	for i: int in range(sprite.frame, first):
		units += frames.get_frame_duration(anim, i)
	for i: int in range(first, sprite.frame):
		units -= frames.get_frame_duration(anim, i)
	return units / frames.get_animation_speed(anim)


func tick(delta: float) -> void:
	_hurt_left = maxf(0.0, _hurt_left - delta)
	sprite.self_modulate = Color(2.2, 1.2, 1.2) if _hurt_left > INVULNERABLE - 0.1 else Color.WHITE
	velocity.y += GRAVITY * delta


func take_hit(damage: int, from_x: float) -> bool:
	if dead or _hurt_left > 0.0:
		return false
	hp -= damage
	_hurt_left = INVULNERABLE
	velocity = Vector2(90.0 if global_position.x >= from_x else -90.0, -110.0)
	if hp <= 0:
		_die()
	return true


func _die() -> void:
	dead = true
	remove_from_group(&"enemies")
	died.emit(self)
	var fade := create_tween()
	fade.tween_property(self, "modulate:a", 0.0, 0.7)
