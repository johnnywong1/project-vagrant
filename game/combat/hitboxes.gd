## Hit and hurt boxes: plain rectangles measured from an actor's feet, mirrored by facing.
class_name HB
extends RefCounted

## Two attacks whose hits begin this close together clash, in seconds.
const PARRY_WINDOW := 0.1
const TICK := 1.0 / 60.0


## `x` is how far in front of the feet the box starts; `y` is negative above the ground.
static func box(feet: Vector2, facing: int, x: float, y: float, w: float, h: float) -> Rect2:
	var left: float = feet.x + x if facing > 0 else feet.x - x - w
	return Rect2(left, feet.y + y, w, h)


## `mine` and `theirs` are seconds until each attack can hit, negative once it can.
## True when one is hitting now (or on the next tick) and the other began, or begins, almost together with it.
static func clash(mine: float, theirs: float) -> bool:
	return minf(mine, theirs) <= TICK and absf(mine - theirs) <= PARRY_WINDOW


## Is an attack from `from_x` on the side a blocker at `x` is facing?
static func in_front(x: float, facing: int, from_x: float) -> bool:
	return (from_x - x) * facing >= 0.0
