## Hit and hurt boxes: plain rectangles measured from an actor's feet, mirrored by facing.
class_name HB
extends RefCounted


## `x` is how far in front of the feet the box starts; `y` is negative above the ground.
static func box(feet: Vector2, facing: int, x: float, y: float, w: float, h: float) -> Rect2:
	var left: float = feet.x + x if facing > 0 else feet.x - x - w
	return Rect2(left, feet.y + y, w, h)
