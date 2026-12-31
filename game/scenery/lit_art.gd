## Loads art with its normal map, if it has one of the same size, so lights fall on it from the right side.
## Knows nothing of `Game`, so the unit tests can use it. Maps are made by tools/normal_maps.py.
class_name LitArt
extends Object

const NORMALS := "res://art/normals/"
const VILLAGE := "res://art/village/%s.png"
const ZONE_PROP := "res://art/zone/prop_%s.png"

static var _cache: Dictionary = {}


static func texture(path: String) -> Texture2D:
	if _cache.has(path):
		return _cache[path]
	var flat: Texture2D = load(path)
	var result: Texture2D = flat
	var normals: String = NORMALS + path.get_file()
	if ResourceLoader.exists(normals):
		var bumps: Texture2D = load(normals)
		if bumps.get_size() == flat.get_size():  # a sheet changed since its map was made: better none than a wrong one
			var lit := CanvasTexture.new()
			lit.diffuse_texture = flat
			lit.normal_texture = bumps
			result = lit
	_cache[path] = result
	return result


static func prop_path(art: String) -> String:
	var village: String = VILLAGE % art
	return village if ResourceLoader.exists(village) else ZONE_PROP % art
