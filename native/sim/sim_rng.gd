class_name SimRng
extends RefCounted
## Small seeded generator (mulberry32). Its state is one 32-bit number, so a save can resume it exactly.
## The only source of chance in the rules: same seed, same car, same price.

const BITS := 0xffffffff

var state := 0

static func make(seed_value: int) -> SimRng:
	var r := SimRng.new()
	r.state = seed_value & BITS
	return r

## Carry on from where the saved game left off. Hand it back with keep() when done.
static func of(g: Dictionary) -> SimRng:
	return make(int(g.rng))

func keep(g: Dictionary) -> void:
	g.rng = state

## 0 up to, but not including, 1. Godot's integers are 64-bit, so every step is cut back to 32 by hand.
func next() -> float:
	state = (state + 0x6d2b79f5) & BITS
	var t := state
	t = ((t ^ (t >> 15)) * (t | 1)) & BITS
	t ^= (t + (t ^ (t >> 7)) * (t | 61)) & BITS
	return (t ^ (t >> 14)) / 4294967296.0

func between(a: float, b: float) -> float:
	return a + (b - a) * next()

## A whole number, both ends included.
func whole(a: int, b: int) -> int:
	return floori(a + (b - a + 1) * next())

func chance(p: float) -> bool:
	return next() < p

func pick(list: Array) -> Variant:
	var i := floori(next() * list.size())
	return list[i] if i < list.size() else null

func weighted(items: Array, weight_of: Callable) -> Variant:
	var weights := PackedFloat64Array()
	var total := 0.0
	for it: Variant in items:
		var w: float = weight_of.call(it)
		weights.append(w)
		total += w
	var roll := next() * total
	for i in items.size():
		roll -= weights[i]
		if roll <= 0.0:
			return items[i]
	return items[-1]

func shuffle(list: Array) -> Array:
	var a := list.duplicate()
	for i in range(a.size() - 1, 0, -1):
		var j := floori(next() * (i + 1))
		var was: Variant = a[i]
		a[i] = a[j]
		a[j] = was
	return a
