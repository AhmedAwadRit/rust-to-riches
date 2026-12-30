class_name SoundBank
## Knows every sound by id. Reads sounds.json, loads files when they are first needed, picks a variation that is not the last one.

const TABLE := "res://audio/sounds.json"
static var _table := {}
static var _root := ""
static var _streams := {}
static var _last := {}
static var _warned := {}

static func table() -> Dictionary:
	if _table.is_empty():
		var t: Variant = JSON.parse_string(FileAccess.get_file_as_string(TABLE))
		if t is Dictionary:
			_table = t.sounds
			_root = t.root
		else:
			push_error("%s is missing or broken" % TABLE)
			_table = {"": {}}
	return _table

## The table entry, or an empty dictionary and one warning.
static func entry(id: String) -> Dictionary:
	var e: Dictionary = table().get(id, {})
	if e.is_empty() and not _warned.has(id):
		_warned[id] = true
		push_warning("No sound called \"%s\"" % id)
	return e

static func path(file: String) -> String:
	table()
	return _root + file

static func stream(file: String) -> AudioStream:
	var s: AudioStream = _streams.get(file)
	if s == null and not _streams.has(file):
		var p := path(file)
		s = ResourceLoader.load(p) as AudioStream if ResourceLoader.exists(p) else null
		if s == null:
			push_warning("Sound file missing: %s" % p)
		if s is AudioStreamOggVorbis:
			s.loop = true # only loops are kept as Vorbis
		_streams[file] = s
	return s

static func pick(id: String) -> AudioStream:
	var files: Array = entry(id).get("files", [])
	if files.is_empty():
		return null
	var i := 0
	if files.size() > 1:
		i = randi() % (files.size() - 1)
		if i >= _last.get(id, files.size()):
			i += 1
		_last[id] = i
	return stream(files[i])

## Loads what is not loaded yet until the time is up. Returns true when everything is in memory.
static func warm(budget_usec: int) -> bool:
	var end := Time.get_ticks_usec() + budget_usec
	for id: String in table():
		for f: String in table()[id].get("files", []):
			if not _streams.has(f):
				stream(f)
				if Time.get_ticks_usec() > end:
					return false
	return true
