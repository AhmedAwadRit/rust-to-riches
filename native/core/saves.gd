extends Node
## Careers on disk. One JSON file per career, written to a temporary file first so a crash cannot eat it, with the last good one kept beside it.

const DIR := "user://saves"
const VERSION := 1

var folder := "user://test_saves" if DisplayServer.get_name() == "headless" or OS.has_environment("RTR_DEV") else DIR: ## a test never comes near the careers of the player
	set(v):
		folder = v
		DirAccess.make_dir_recursive_absolute(v)

func _ready() -> void:
	DirAccess.make_dir_recursive_absolute(folder)

func _path(id: String) -> String:
	return "%s/%s.json" % [folder, id.validate_filename()]

## Newest first: [{id, name, day, cash, cars, played, saved_at, broken}]
func list() -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	for f in DirAccess.get_files_at(folder):
		if not f.ends_with(".json"):
			continue
		var id := f.get_basename()
		var d := read(id)
		if d.is_empty():
			out.append({"id": id, "name": id, "broken": true, "saved_at": 0})
		else:
			var m: Dictionary = d.meta.duplicate()
			m.id = id
			out.append(m)
	out.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return a.get("saved_at", 0) > b.get("saved_at", 0))
	return out

func newest() -> String:
	for m in list():
		if not m.get("broken", false):
			return m.id
	return ""

func new_id() -> String:
	var n := 1
	while FileAccess.file_exists(_path("career_%d" % n)):
		n += 1
	return "career_%d" % n

## {meta, g, native}. Falls back to the copy from the save before when the newest one cannot be read.
func read(id: String) -> Dictionary:
	for p: String in [_path(id), _path(id) + ".bak"]:
		if FileAccess.file_exists(p):
			var j := JSON.new()
			if j.parse(FileAccess.get_file_as_string(p)) == OK and j.data is Dictionary and j.data.get("g") is Dictionary and j.data.get("meta") is Dictionary:
				return j.data
	return {}

func write(id: String, meta: Dictionary, g: Dictionary, native: Dictionary) -> bool:
	var p := _path(id)
	meta.saved_at = int(Time.get_unix_time_from_system())
	meta.version = VERSION
	var f := FileAccess.open(p + ".tmp", FileAccess.WRITE)
	if f == null:
		push_warning("Could not save: %s" % error_string(FileAccess.get_open_error()))
		return false
	var ok := f.store_string(JSON.stringify({"meta": meta, "g": g, "native": native}, "", false, true))
	f.close()
	if not ok:
		return false
	if FileAccess.file_exists(p):
		DirAccess.rename_absolute(p, p + ".bak")
	return DirAccess.rename_absolute(p + ".tmp", p) == OK

func remove(id: String) -> void:
	for p: String in [_path(id), _path(id) + ".bak", _path(id) + ".tmp"]:
		if FileAccess.file_exists(p):
			OS.move_to_trash(ProjectSettings.globalize_path(p))
	var photos := "%s/%s_photos" % [folder, id.validate_filename()] # of the cars you sold, see album.gd
	if DirAccess.dir_exists_absolute(photos):
		OS.move_to_trash(ProjectSettings.globalize_path(photos))
