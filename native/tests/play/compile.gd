extends SceneTree
## Loads every script and scene of the game and says which do not compile: gd.sh --headless -s res://tests/play/compile.gd

func _init() -> void:
	_go.call_deferred()

func _go() -> void:
	var bad := 0
	var n := 0
	for dir: String in ["core", "player", "main", "play", "sim", "mech", "ui", "audio", "shaders", "world", "vehicles", "people"]:
		for p in _files("res://" + dir):
			n += 1
			var r := load(p)
			if r == null or (r is GDScript and not r.can_instantiate() and not r.is_abstract()):
				bad += 1
				print("FAIL ", p)
	print("%d files, %d do not load" % [n, bad])
	quit(1 if bad else 0)

func _files(d: String) -> PackedStringArray:
	var out := PackedStringArray()
	for f in DirAccess.get_files_at(d):
		if f.ends_with(".gd") or f.ends_with(".tscn"):
			out.append(d + "/" + f)
	for k in DirAccess.get_directories_at(d):
		out.append_array(_files(d + "/" + k))
	return out
