class_name ScreenStack extends CanvasLayer
## Opens screens by name and keeps the order. The game talks to this and to the HUD, and to nothing else in ui/.
##   stack.show_screen("pause", {...})    stack.refresh("pause", {...})    stack.close_top()    await stack.ask({...})
## Every choice arrives as action(screen, id, data).

signal action(screen: String, id: String, data: Dictionary)
signal emptied
signal covered(on: bool)     ## a screen lies over the game, or none does any more. One you can walk behind (the toolbox) does not count

const PATH := "res://ui/screens/%s.tscn"

var _open: Array[Screen] = []

func _init() -> void:
	layer = 10
	process_mode = Node.PROCESS_MODE_ALWAYS

func show_screen(id: String, data := {}, replace := false) -> Screen:
	if replace:
		close_top()
	elif top():
		top().visible = false
	var s: Screen = (load(PATH % id) as PackedScene).instantiate()
	s.name = id.to_pascal_case()
	s.set_meta("id", id)
	_open.append(s)
	add_child(s)
	s.action.connect(func(a: String, d: Dictionary) -> void: action.emit(id, a, d))
	s.open(data)
	_tell()
	return s

func _tell(asking := false) -> void:
	covered.emit(asking or top() != null and not top().see_through)

func top() -> Screen:
	return _open[-1] if _open else null

func find_screen(id: String) -> Screen:
	for s in _open:
		if s.get_meta("id") == id:
			return s
	return null

func refresh(id: String, data := {}) -> void:
	var s := find_screen(id)
	if s:
		s.refresh(data)

func close_top() -> void:
	if _open.is_empty():
		return
	_open.pop_back().close()
	var s := top()
	if s:
		s.visible = true
		s.modulate.a = 1.0
		s._first.call_deferred(s.get_meta("lit", ""))
		_tell()
	else:
		covered.emit(false)
		emptied.emit()

func close_all() -> void:
	while _open:
		_open.pop_back().close()
	covered.emit(false)
	emptied.emit()

## Asks something over whatever is open: var yes: bool = await stack.ask({title, text, yes, no, danger})
func ask(data: Dictionary) -> bool:
	return await ask_with("confirm", data)

## The same with another sheet that answers "yes" or "no": await stack.ask_with("slip", {title, rows, before, total, after})
func ask_with(id: String, data: Dictionary) -> bool:
	var f := get_viewport().gui_get_focus_owner()
	var s: Screen = (load(PATH % id) as PackedScene).instantiate()
	add_child(s)
	s.open(data)
	_tell(true)
	var got: Array = await s.action
	s.close()
	_tell()
	if is_instance_valid(f) and f.is_inside_tree():
		f.grab_focus()
	return got[0] == "yes"
