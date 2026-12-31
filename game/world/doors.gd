## Doors between levels. The player walks to the middle of one, turns into the dark and is gone; the next level
## starts with them stepping out of its matching door. E uses a door you stand at. An "auto" door, like the castle
## gate, also takes you when you walk up to it, but not straight after you came out of it.
class_name Doors
extends Node2D

signal went_through(to: String)

const REACH := 14.0      # px from the middle: near enough for E, and to show the hint
const AUTO_REACH := 5.0
const REARM := 24.0      # an auto door you came out of works again once you were this far away
const WALK_LIMIT := 0.5  # seconds: longest walk to the middle
const TURN_IN := 0.4
const STEP_OUT := 0.45
const DARK := Color(0.04, 0.03, 0.06)
const DEPTH := 3.0       # px the player rises while going in, so it reads as farther away

var player: Player
var level: Level
var curtain: ColorRect
var busy: bool = false
var want_use: bool = false  # tests press E with this
var _resting: String = ""   # the auto door the player just came out of, by where it leads


func _ready() -> void:
	z_index = 5


## Puts the player in the door that leads back to `from`. Without such a door they stay at the spawn point.
func arrive(from: String) -> void:
	for door: Dictionary in level.doors:
		if door["to"] != from:
			continue
		player.position = Vector2(door["at"][0], door["at"][1])
		player.face(int(door.get("out", 1)))
		_resting = from
		_hold(true)
		player.play(&"walk")
		player.modulate = DARK
		player.sprite.position.y = -DEPTH
		var out: Tween = create_tween().set_parallel()
		out.tween_property(player, "modulate", Color.WHITE, STEP_OUT)
		out.tween_property(player.sprite, "position:y", 0.0, STEP_OUT)
		out.chain().tween_callback(_hold.bind(false))
		return


func _process(_delta: float) -> void:
	queue_redraw()
	if busy or player.dead:
		return
	var pressed: bool = want_use or (not player.scripted and Input.is_action_just_pressed("use"))
	want_use = false
	var door: Dictionary = level.door_near(player.position, REARM)
	if door.is_empty() or door["to"] != _resting:
		_resting = ""
	if door.is_empty() or not _can_use():
		return
	var gap: float = absf(player.position.x - float(door["at"][0]))
	var walked_in: bool = door.get("auto", false) and _resting == "" and gap <= AUTO_REACH
	if walked_in or (pressed and gap <= REACH):
		enter(door)


func _can_use() -> bool:
	return player.is_on_floor() and player.state == Player.State.MOVE and player.in_control()


func enter(door: Dictionary) -> void:
	busy = true
	_quiet_player()
	player.scripted = true
	for node: Node in get_tree().get_nodes_in_group(&"enemies"):
		node.process_mode = Node.PROCESS_MODE_DISABLED  # nobody strikes someone who has left
	var middle: float = door["at"][0]
	var walked: float = 0.0
	while absf(player.position.x - middle) > 2.0 and walked < WALK_LIMIT:
		player.want_dir = signf(middle - player.position.x)
		player.want_sneak = true  # slow enough to stop on the spot
		await get_tree().physics_frame
		walked += get_physics_process_delta_time()
	_hold(true)
	player.position.x = middle
	player.play(&"walk")
	var turn: Tween = create_tween().set_parallel()
	turn.tween_property(player, "modulate", DARK, TURN_IN)
	turn.tween_property(player.sprite, "position:y", -DEPTH, TURN_IN)
	turn.chain().tween_property(player, "modulate:a", 0.0, 0.12)
	turn.chain().tween_property(curtain, "modulate:a", 1.0, 0.25)
	await turn.finished
	went_through.emit(door["to"])


## Holds the player still, for as long as the tweens move them.
func _hold(on: bool) -> void:
	busy = on
	_quiet_player()
	player.velocity = Vector2.ZERO
	player.set_physics_process(not on)


func _quiet_player() -> void:
	for property: Dictionary in player.get_property_list():
		var id: String = property["name"]
		if id.begins_with("want_"):
			player.set(id, 0.0 if property["type"] == TYPE_FLOAT else false)


## "E" over the door while pressing it would work.
func _draw() -> void:
	if busy or player.dead or not _can_use():
		return
	var door: Dictionary = level.door_near(player.position, REACH)
	if door.is_empty() or (door.get("auto", false) and _resting == ""):
		return
	var text: String = "[E] " + str(door.get("hint", "Enter"))
	var font: Font = ThemeDB.fallback_font
	var width: float = ceilf(font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, 8).x)
	var at := Vector2(maxf(4.0, float(door["at"][0]) - roundf(width / 2.0)), float(door["at"][1]) - 58.0)
	draw_rect(Rect2(at - Vector2(3, 9), Vector2(width + 6, 12)), Color("18151ae0"))
	draw_string(font, at, text, HORIZONTAL_ALIGNMENT_LEFT, -1, 8, Color("c4b99c"))
