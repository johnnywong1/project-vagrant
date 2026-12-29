## Rules and data checks with no game running:
##   godot --headless --path . -s res://game/tests/unit_tests.gd
extends SceneTree

var _passed: int = 0
var _failed: int = 0


func _init() -> void:
	_sprites()
	_levels()
	_hitboxes()
	print("RESULT %d/%d" % [_passed, _passed + _failed])
	quit(1 if _failed > 0 else 0)


func check(ok: bool, what: String) -> void:
	if ok:
		_passed += 1
	else:
		_failed += 1
		print("FAIL ", what)


func _json(path: String) -> Dictionary:
	var data: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
	return data if data is Dictionary else {}


func _sprites() -> void:
	var sheets: Dictionary = _json("res://art/sprites.json")
	check(sheets.size() > 0, "art/sprites.json loads")
	for id: String in sheets:
		var info: Dictionary = sheets[id]
		var texture: Texture2D = load(info["file"])
		check(texture != null, "%s: sheet exists" % id)
		if texture == null:
			continue
		var width: int = info["frame"][0]
		var height: int = info["frame"][1]
		var columns: int = 0
		var anims: Dictionary = info["anims"]
		for anim: String in anims:
			var ms: Array = anims[anim]["ms"]
			columns = maxi(columns, ms.size())
		check(texture.get_width() == width * columns and texture.get_height() == height * anims.size(),
				"%s: sheet is %dx%d frames of %dx%d" % [id, columns, anims.size(), width, height])


func _levels() -> void:
	for file: String in DirAccess.get_files_at("res://game/data/levels"):
		if not file.ends_with(".json"):
			continue
		var rows: Array = _json("res://game/data/levels/" + file).get("rows", [])
		check(rows.size() > 0, "%s: has rows" % file)
		var players: int = 0
		for row: String in rows:
			check(row.length() == (rows[0] as String).length(), "%s: rows are the same width" % file)
			players += row.count("P")
		check(players == 1, "%s: exactly one player spawn, found %d" % [file, players])
		check(not (rows[-1] as String).contains("."), "%s: the bottom row is solid" % file)


func _hitboxes() -> void:
	var right: Rect2 = HB.box(Vector2(100, 50), 1, 2, -20, 24, 20)
	var left: Rect2 = HB.box(Vector2(100, 50), -1, 2, -20, 24, 20)
	check(right == Rect2(102, 30, 24, 20), "box facing right: %s" % right)
	check(left == Rect2(74, 30, 24, 20), "box facing left mirrors: %s" % left)
