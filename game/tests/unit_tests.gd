## Rules and data checks with no game running:
##   godot --headless --path . -s res://game/tests/unit_tests.gd
extends SceneTree

var _passed: int = 0
var _failed: int = 0


func _init() -> void:
	_sprites()
	_levels()
	_zone_art()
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


func _zone_art() -> void:
	for tile: String in ["castle_cobble", "dwarf_block", "dirt", "wood_planks"]:
		var fill: Texture2D = load("res://art/zone/%s_64.png" % tile)
		var edges: Texture2D = load("res://art/zone/edges_%s.png" % tile)
		check(fill != null and fill.get_size() == Vector2(64, 64), "%s: 64x64 material" % tile)
		check(edges != null and edges.get_size() == Vector2(256, 64), "%s: 16 edge masks, 4 variants" % tile)
	for file: String in DirAccess.get_files_at("res://game/data/levels"):
		if file.ends_with(".json"):
			var props: Array = _json("res://game/data/levels/" + file).get("props", [])
			for prop: Dictionary in props:
				check(ResourceLoader.exists("res://art/zone/prop_%s.png" % prop["art"]), "%s: prop %s exists" % [file, prop["art"]])


func _hitboxes() -> void:
	var right: Rect2 = HB.box(Vector2(100, 50), 1, 2, -20, 24, 20)
	var left: Rect2 = HB.box(Vector2(100, 50), -1, 2, -20, 24, 20)
	check(right == Rect2(102, 30, 24, 20), "box facing right: %s" % right)
	check(left == Rect2(74, 30, 24, 20), "box facing left mirrors: %s" % left)
	check(HB.clash(0.0, 0.05) and HB.clash(0.05, 0.0) and HB.clash(-0.05, 0.0), "attacks that begin together clash")
	check(not HB.clash(-0.15, 0.0) and not HB.clash(0.0, 0.15), "attacks well apart do not")
	check(not HB.clash(0.06, 0.05), "nothing clashes before either attack can hit")
	check(not HB.clash(0.0, INF), "no clash with an enemy that is not attacking")
	check(HB.in_front(10.0, 1, 20.0) and not HB.in_front(10.0, 1, 5.0) and HB.in_front(10.0, -1, 5.0), "front and back")
