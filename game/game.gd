## Game: the autoload every screen shares. Reads art/sprites.json and turns sheets into SpriteFrames.
extends Node

const LEVELS := "res://game/data/levels/%s.json"
const START := "village"

var sheets: Dictionary = {}
var level_path: String = LEVELS % START
var came_from: String = ""  # the level left through a door just now
var carried_hp: int = 0  # health brought through a door; 0 means start with full health
var _cache: Dictionary = {}


func _ready() -> void:
	sheets = load_json("res://art/sprites.json")
	if has_flag("--play-test"):  # the tests were measured in the hall
		level_path = LEVELS % "test_hall"


func has_flag(flag: String) -> bool:
	return flag in OS.get_cmdline_user_args()


func load_json(path: String) -> Dictionary:
	var data: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
	assert(data is Dictionary, "bad JSON: " + path)
	return data


func frames_for(sheet: String) -> SpriteFrames:
	if _cache.has(sheet):
		return _cache[sheet]
	var info: Dictionary = sheets[sheet]
	var texture: Texture2D = LitArt.texture(info["file"])
	var cell := Vector2(info["frame"][0], info["frame"][1])
	var frames := SpriteFrames.new()
	frames.remove_animation(&"default")
	var anims: Dictionary = info["anims"]
	for anim: String in anims:
		var spec: Dictionary = anims[anim]
		var ms: Array = spec["ms"]
		var row: int = spec["row"]
		var loops: bool = spec["loop"]
		frames.add_animation(anim)
		frames.set_animation_loop(anim, loops)
		# speed 1000 means each frame's "duration" is simply its length in milliseconds
		frames.set_animation_speed(anim, 1000.0)
		for i: int in ms.size():
			var atlas := AtlasTexture.new()
			atlas.atlas = texture
			atlas.region = Rect2(Vector2(i, row) * cell, cell)
			var length: float = ms[i]
			frames.add_frame(anim, atlas, length)
	_cache[sheet] = frames
	return frames
