extends RefCounted
## What the game picks for a PC it has never seen, and that nothing a screen offers is forgotten when it is saved.

const T := preload("res://tests/t.gd")
const S := preload("res://core/settings.gd")

func test_first_start() -> void:
	var own := RenderingDevice.DEVICE_TYPE_DISCRETE_GPU
	T.check(S.pick(own, 1920 * 1080).render_scale == 1.0, "1080p is drawn in full")
	var big: Dictionary = S.pick(own, 3072 * 1920)
	T.check(big.preset == "high" and big.render_scale > 0.55 and big.render_scale < 0.68, "a big monitor is scaled up from about 1080p, got %s" % big.render_scale)
	T.check(S.pick(own, 3840 * 2160).render_scale >= 0.5, "never less than half")
	var small: Dictionary = S.pick(RenderingDevice.DEVICE_TYPE_INTEGRATED_GPU, 1920 * 1080)
	T.check(small.preset == "low" and small.render_scale < 0.8, "graphics inside the processor start low")

func test_presets_know_the_same_things() -> void:
	for p: String in S.PRESETS:
		for k: String in S.PRESETS[p]:
			T.check(S.DEFAULTS.graphics.has(k), "%s sets %s, which can be saved" % [p, k])

func test_every_row_can_be_saved() -> void:
	var rows := RegEx.create_from_string("_(?:pick|onoff|slide)\\(\"(\\w+)\", \"(\\w+)\"")
	for m: RegExMatch in rows.search_all(FileAccess.get_file_as_string("res://ui/screens/settings.gd")):
		T.check(S.DEFAULTS.get(m.get_string(1), {}).has(m.get_string(2)), "%s/%s has a default, or it would be lost" % [m.get_string(1), m.get_string(2)])
