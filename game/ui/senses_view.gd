## Debug view of stealth, off until V, F3 or the button on screen: the player's noises spreading out, and what each enemy can see.
## It draws what the game itself uses (the `noise` signal, Enemy.in_view, Enemy.eyes and real walls),
## so changing those numbers changes the picture. An enemy hears a noise when the ring reaches the dot
## at its feet, and sees the player when the dot on the player's chest is inside its colored area.
## A sleeper sees nothing; its dot is violet, and it wakes when a ring's violet inner circle reaches it.
class_name SensesView
extends Node2D

const KEY := KEY_F3
const EASY_KEY := KEY_V  # F3 needs Fn on many laptops
const SPREAD := 0.25  # seconds for a ring to grow to its full reach. Enemies hear it at once
const FADE := 0.6     # then how long the full reach stays, fading
const RAY_STEP := PI / 360.0
const FAR := 1000.0   # beyond any enemy's sight

const SOUND := Color("8fd0e8")
const ASLEEP := Color("b08ae0")
const VISION := {
	Enemy.Awareness.CALM: Color("9fc46a"),
	Enemy.Awareness.SUSPICIOUS: Color("e0c060"),
	Enemy.Awareness.ALERT: Color("ff5a48"),
}

static var shown: bool = false  # static, so it stays on when the hall restarts

var player: Player
var rings: Array[Dictionary] = []  # at, radius, age


func _ready() -> void:
	z_index = 4
	var bright := CanvasItemMaterial.new()
	bright.light_mode = CanvasItemMaterial.LIGHT_MODE_UNSHADED
	material = bright
	visible = shown
	player.noise.connect(_on_noise)


func _unhandled_key_input(event: InputEvent) -> void:
	var key: InputEventKey = event as InputEventKey
	if key != null and key.pressed and not key.echo and key.physical_keycode in [KEY, EASY_KEY]:
		toggle()


func toggle() -> void:
	shown = not shown
	visible = shown


func _physics_process(delta: float) -> void:
	for ring: Dictionary in rings:
		ring["age"] += delta
	rings = rings.filter(func(ring: Dictionary) -> bool: return ring["age"] < SPREAD + FADE)
	if visible:
		queue_redraw()


func _on_noise(at: Vector2, radius: float) -> void:
	rings.append({"at": at, "radius": radius, "age": 0.0})


func _draw() -> void:
	var sleeper: Enemy = null
	for node: Node in get_tree().get_nodes_in_group(&"enemies"):
		var enemy: Enemy = node
		_draw_vision(enemy)
		if enemy.asleep and not enemy.dead:
			sleeper = enemy
		_draw_dot(enemy.global_position, ASLEEP if enemy.asleep else SOUND)
	for ring: Dictionary in rings:
		var age: float = ring["age"]
		var radius: float = ring["radius"]
		var strength: float = 1.0 - clampf((age - SPREAD) / FADE, 0.0, 1.0)
		var grown: float = radius * clampf(age / SPREAD, 0.0, 1.0)
		draw_circle(ring["at"], grown, Color(SOUND, 0.08 * strength))
		draw_arc(ring["at"], maxf(grown, 1.0), 0.0, TAU, 64, Color(SOUND, 0.9 * strength), 1.0)
		var woken: float = sleeper.hearing(radius) if sleeper != null else 0.0
		if woken > 0.0:
			draw_arc(ring["at"], maxf(minf(grown, woken), 1.0), 0.0, TAU, 48, Color(ASLEEP, 0.9 * strength), 1.0)
	if not player.dead:
		_draw_dot(player.global_position + Enemy.CHEST, Color.WHITE)


func _draw_vision(enemy: Enemy) -> void:
	var edge: PackedVector2Array = outline(enemy)
	if edge.size() < 2:
		return
	var color: Color = VISION[enemy.awareness]
	var points: PackedVector2Array = [enemy.eyes()]
	points.append_array(edge)
	var corners: PackedInt32Array = []
	for i: int in range(1, points.size() - 1):
		corners.append_array([0, i, i + 1])
	RenderingServer.canvas_item_add_triangle_array(get_canvas_item(), corners, points, [Color(color, 0.13)])
	points.append(points[0])
	draw_polyline(points, Color(color, 0.7), 1.0)


func _draw_dot(at: Vector2, color: Color) -> void:
	draw_rect(Rect2(at.round() - Vector2(2, 2), Vector2(4, 4)), Color("120e18"))
	draw_rect(Rect2(at.round() - Vector2(1, 1), Vector2(2, 2)), color)


## How far the enemy sees in each direction, going around from its eyes. A chest inside is seen.
static func outline(enemy: Enemy) -> PackedVector2Array:
	var eyes: Vector2 = enemy.eyes()
	var edge: PackedVector2Array = []
	var alert: bool = enemy.awareness == Enemy.Awareness.ALERT
	var half: float = deg_to_rad(enemy.alert_view_angle if alert else enemy.view_angle) - 0.0001
	var count: int = ceili(2.0 * half / RAY_STEP)
	for i: int in count + 1:
		# from one side of the cone to the other, both sides exactly
		var way: Vector2 = Vector2(enemy.facing, 0).rotated(lerpf(-half, half, float(i) / count))
		var near: float = 0.0
		var far: float = FAR
		while far - near > 0.5:
			var middle: float = (near + far) / 2.0
			if enemy.in_view(eyes + way * middle - Enemy.CHEST):
				near = middle
			else:
				far = middle
		if near == 0.0:
			continue
		var wall: Dictionary = enemy.ray(eyes, eyes + way * near)
		edge.append(eyes + way * near if wall.is_empty() else wall["position"])
	return edge
