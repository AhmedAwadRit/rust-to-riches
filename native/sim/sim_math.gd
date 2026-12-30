class_name SimMath
extends RefCounted
## Number and list helpers that behave exactly like the JavaScript ones the rules were written with.

## Math.round: a half always goes up, below zero too. Godot's round() sends it away from zero.
static func js_round(v: float) -> int:
	var f := floorf(v)
	return int(f) + (1 if v - f >= 0.5 else 0)

## 1234567 as "1,234,567".
static func commas(v: int) -> String:
	var s := str(absi(v))
	var out := ""
	while s.length() > 3:
		out = "," + s.right(3) + out
		s = s.left(-3)
	return ("-" if v < 0 else "") + s + out

## The list without this very item. Dictionaries with `==` compare what is in them, so this asks for the same object.
static func without(list: Array, item: Variant) -> Array:
	return list.filter(func(x: Variant) -> bool: return not is_same(x, item))

## The first one with this id, or null.
static func by_id(list: Array, id: Variant) -> Variant:
	if id == null:
		return null
	for x: Dictionary in list:
		if x.get("id") == id:
			return x
	return null

## A sorted copy. Equal ones keep their order, which Godot's own sort does not promise and the rules rely on.
static func sorted_by(list: Array, key: Callable, down := false) -> Array:
	var out: Array = []
	var keys := PackedFloat64Array()
	for x: Variant in list:
		var k: float = key.call(x)
		var at := out.size()
		while at > 0 and (keys[at - 1] < k if down else keys[at - 1] > k):
			at -= 1
		out.insert(at, x)
		keys.insert(at, k)
	return out

## True when the two lists share something.
static func overlap(a: Array, b: Array) -> bool:
	for x: Variant in a:
		if b.has(x):
			return true
	return false
