class_name OfficePhone
extends Node
## The phone on the desk. It rings in the morning when somebody new is looking for a certain car, until you pick it up or they give up.

const PLACE := "office_things/phone"
const PATIENCE := 29.0            ## five rings

var ringing := false
var garage: Node3D
var _left := 0.0
var _loop := 0

func ring() -> void:
	if ringing or garage == null or not garage.has_node(PLACE):
		return
	ringing = true
	_left = PATIENCE
	_loop = _sfx("loop", ["phone_ring", _at()])

## You lift it. Also when nobody rang.
func pick_up() -> void:
	hush()
	if garage and garage.has_node(PLACE):
		_sfx("play", ["phone_pickup", _at()])

func hush() -> void:
	if ringing:
		ringing = false
		_sfx("stop", [_loop, 0.05])

func _process(dt: float) -> void:
	if ringing:
		_left -= dt
		if _left <= 0.0:
			hush()

func _exit_tree() -> void:
	hush()

func _at() -> Vector3:
	return (garage.get_node(PLACE) as Node3D).global_position + Vector3.UP * 0.05

func _sfx(what: String, with: Array) -> int:
	var s := get_node_or_null("/root/Sfx") if is_inside_tree() else null
	var got: Variant = s.callv(what, with) if s else 0
	return int(got) if got != null else 0
