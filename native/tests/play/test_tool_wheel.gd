extends "res://tests/mech/base.gd"
## The tool wheel tells a tap from a hold, also on a PC that only manages a few pictures a second.

func _after(frames_: Array) -> bool:
	var box: Control = (load("res://ui/screens/toolbox.gd") as GDScript).new()
	for dt: float in frames_:
		box._process(dt)
	var held: bool = box._seen > box.TAP
	box.free()
	return held

func test_hold_and_tap() -> void:
	ok(_after([0.2, 0.2, 0.2]), "0.6 s at 5 frames a second is a hold")
	ok(_after(range(30).map(func(_i: int) -> float: return 0.0167)), "half a second at 60 is a hold")
	ok(not _after([0.9]), "one long frame while the wheel is made is still a tap")
	ok(not _after([0.05, 0.05, 0.05]), "a short press is a tap")
