extends Node
## Player settings: loads, saves, applies. Everything that draws asks here and listens to `changed`.

signal changed(section: String, key: String)
signal device_changed(pad: bool)

const PATH := "user://settings.cfg"
const TEST_PATH := "user://settings_test.cfg" ## a test never writes into what the player has chosen
const DEFAULTS := {
	"display": {"mode": "borderless", "width": 0, "height": 0, "screen": 0, "vsync": true, "max_fps": 0, "driver": "d3d12", "ui_scale": 1.0, "fov": 60.0},
	"graphics": {"preset": "high", "render_scale": 1.0, "sharpness": 0.2, "aa": "msaa2", "shadows": 2, "gi": 1, "ssao": 1, "ssil": 0, "ssr": 0, "fog": 1, "glow": true,
		"dof": true, "textures": 2, "detail": 2, "brightness": 1.0, "keep_pace": true},
	"audio": {"master": 0.9, "music": 0.6, "ambience": 0.8, "engines": 0.9, "tools": 0.9, "interface": 0.7, "voices": 0.8, "mute_unfocused": true},
	"controls": {"sensitivity": 1.0, "pad_sensitivity": 1.0, "invert_y": false, "crouch_toggle": true, "sprint_toggle": false, "bindings": {}},
	"gameplay": {"wrench": "simple", "auto_socket": false, "head_bob": 0.5, "subtitles": true, "hints": true, "helping_hand": true, "goals": true, "reduced_motion": false, "skin": 2, "gloves": false,
		"assist": "guided", "legend": true, "taught": false, "offered": false} # wrench: simple, assisted, manual. assist: guided, standard, expert. taught: somebody has been through "Your first flip" here,
}

## What each preset sets. Measured on the reference PC, see docs/PERFORMANCE_REPORT.md.
const PRESETS := {
	"low": {"render_scale": 0.77, "aa": "fxaa", "shadows": 0, "gi": 0, "ssao": 0, "ssil": 0, "ssr": 0, "fog": 0, "glow": true, "dof": false, "textures": 1, "detail": 0},
	"medium": {"render_scale": 1.0, "aa": "smaa", "shadows": 1, "gi": 0, "ssao": 1, "ssil": 0, "ssr": 0, "fog": 0, "glow": true, "dof": true, "textures": 2, "detail": 1},
	"high": {"render_scale": 1.0, "aa": "msaa2", "shadows": 2, "gi": 1, "ssao": 1, "ssil": 0, "ssr": 0, "fog": 1, "glow": true, "dof": true, "textures": 2, "detail": 2},
	"ultra": {"render_scale": 1.0, "aa": "msaa4", "shadows": 3, "gi": 2, "ssao": 2, "ssil": 1, "ssr": 1, "fog": 2, "glow": true, "dof": true, "textures": 2, "detail": 3},
}

## How many pixels each preset draws in full, and how many it draws on a bigger monitor, where the picture is put together from several smaller ones
## (FSR 2). A big monitor is what costs most. At half the size FSR 2 looks cleaner than single frames at 70 %, and takes about half the time.
## "High" does it from 1920 x 1080 on: thin seams and wires hold together better than with MSAA, and the garage takes 20 ms instead of 24.
const PIXELS := {"low": [1.2e6, 1.2e6], "medium": [2.2e6, 1.5e6], "high": [1.3e6, 1.3e6], "ultra": [6.0e6, 3.0e6]}

const FORMAT := 3  ## of the saved file. Until 2 it named a graphics driver nobody had chosen, until 3 there was no simple way to work on a car

var values := {}
var _picked := false  ## the game has looked at this PC once, or the player has chosen
var pad := false  ## the last thing touched was a controller
var _pad_id := 0  ## which one
var pace := Pace.new()
var _second := {"t": 0.0, "n": 0, "card": 0.0}

func _init() -> void:
	for s: String in DEFAULTS:
		values[s] = DEFAULTS[s].duplicate(true)
	var f := ConfigFile.new()
	if f.load(_path()) == OK:
		for s: String in DEFAULTS:
			for k: String in DEFAULTS[s]:
				var v: Variant = f.get_value(s, k, DEFAULTS[s][k])
				if typeof(v) == typeof(DEFAULTS[s][k]) or (v is float and DEFAULTS[s][k] is int) or (v is int and DEFAULTS[s][k] is float):
					values[s][k] = v
		_picked = f.get_value("start", "picked", false) or values.graphics != DEFAULTS.graphics
		values.display.driver = driver_of(f)
		if int(f.get_value("start", "format", 1)) < 3:
			values.gameplay.wrench = DEFAULTS.gameplay.wrench
	values.display.driver = LastRun.known(values.display.driver)
	Controls.install(values.controls.bindings)

## Vulkan was the standard up to demo 0.1 and is in every file saved with it. On an AMD card with an old driver it broke off within a minute or two
## (docs/KNOWN_ISSUES.md), so only a choice made since then counts.
static func driver_of(f: ConfigFile) -> String:
	var v: Variant = f.get_value("display", "driver", DEFAULTS.display.driver)
	return v if v is String and int(f.get_value("start", "format", 1)) >= 2 else str(DEFAULTS.display.driver)

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	if LastRun.counts() and not OS.has_feature("editor") and LastRun.use(get_tree(), values.display.driver):
		return
	if not _picked and DisplayServer.get_name() != "headless" and not OS.has_environment("RTR_DEV"):
		var s := DisplayServer.screen_get_size(clampi(int(values.display.screen), 0, DisplayServer.get_screen_count() - 1))
		values.graphics.merge(pick(RenderingServer.get_video_adapter_type(), s.x * s.y), true)
		save()
	apply_display()
	_refit()
	apply_graphics()
	get_tree().root.size_changed.connect(func() -> void:
		if _refit():
			apply_graphics())
	get_tree().node_added.connect(func(n: Node) -> void:
		if n is WorldEnvironment:
			_environment.call_deferred(n)
		elif n is VoxelGI:
			n.add_to_group("light_grid")
		elif n is Light3D and plain():
			_plain_lamp(n)
			n.visible = values.graphics.gi > 0)

const FULL := 0.95  ## from this render scale on, edges are smoothed within one frame. Below it the picture is put together from several

## What suits a PC that starts the game for the first time.
static func pick(card: RenderingDevice.DeviceType, pixels: int) -> Dictionary:
	return fit("high" if card == RenderingDevice.DEVICE_TYPE_DISCRETE_GPU else "low", pixels)

## A preset on a monitor of so many pixels.
static func fit(preset: String, pixels: int) -> Dictionary:
	var out: Dictionary = PRESETS[preset].duplicate()
	out.preset = preset
	out.render_scale = 1.0
	if pixels > PIXELS[preset][0] / (FULL * FULL):
		out.render_scale = clampf(snappedf(sqrt(PIXELS[preset][1] / pixels), 0.01), 0.5, 1.0)
		if preset != "low": # that one stays with the cheapest way
			out.aa = "fsr2"
	return out

## A preset follows the window: a small one is drawn in full, a big monitor is not. What the player has set by hand stays. True if that changed anything.
func _refit() -> bool:
	var g: Dictionary = values.graphics
	if not PRESETS.has(g.preset) or DisplayServer.get_name() == "headless":
		return false
	var want := fit(g.preset, _pixels())
	if want.render_scale == g.render_scale and want.aa == g.aa:
		return false
	g.render_scale = want.render_scale
	g.aa = want.aa
	return true

## The pixels the game has to fill now.
func _pixels() -> int:
	var s := DisplayServer.window_get_size() if DisplayServer.get_name() != "headless" else Vector2i(1920, 1080)
	return s.x * s.y

## Counts the pictures of every second and lets Pace decide. Tests that measure or compare pictures (RTR_DEV) want them all alike.
func _process(dt: float) -> void:
	if not values.graphics.keep_pace or OS.has_environment("RTR_DEV") and not OS.has_environment("RTR_PACE") or DisplayServer.get_name() == "headless":
		return
	var v := get_viewport().get_viewport_rid()
	if _second.n == 0 and _second.t == 0.0:
		RenderingServer.viewport_set_measure_render_time(v, true)
	_second.t += dt
	_second.n += 1
	_second.card += RenderingServer.viewport_get_measured_render_time_gpu(v)
	if _second.t < 1.0:
		return
	var longest: bool = dt > 0.25 # something was being loaded
	var goal := Pace.GOAL
	var monitor := DisplayServer.screen_get_refresh_rate(get_window().current_screen)
	if monitor > 20.0:
		goal = minf(goal, monitor)
	if values.display.max_fps > 0:
		goal = minf(goal, values.display.max_fps)
	if not longest and (get_window().has_focus() or OS.has_environment("RTR_PACE")) and pace.second(_second.n / _second.t, _second.card / _second.n, goal):
		_scale()
	_second.t = 0.0
	_second.n = 0
	_second.card = 0.0

func _scale() -> void:
	var g: Dictionary = values.graphics
	var v := get_viewport()
	var s := clampf(g.render_scale, 0.5, 1.5)
	if g.keep_pace and pace.step > 0:
		s = maxf(s * Pace.STEPS[pace.step], 0.4)
	v.scaling_3d_scale = s
	if v.scaling_3d_mode != Viewport.SCALING_3D_MODE_FSR2:
		v.scaling_3d_mode = Viewport.SCALING_3D_MODE_FSR if s < 0.99 else Viewport.SCALING_3D_MODE_BILINEAR

func _input(e: InputEvent) -> void:
	var was := pad
	if e is InputEventJoypadButton or (e is InputEventJoypadMotion and absf(e.axis_value) > 0.4):
		pad = true
		_pad_id = e.device
	elif e is InputEventKey or e is InputEventMouseButton or (e is InputEventMouseMotion and e.relative.length() > 2.0):
		pad = false
	if pad != was:
		device_changed.emit(pad)

## A stick of the controller in use, for screens that point with it.
func stick(x: JoyAxis, y: JoyAxis) -> Vector2:
	return Vector2(Input.get_joy_axis(_pad_id, x), Input.get_joy_axis(_pad_id, y))

func get_value(section: String, key: String, fallback: Variant = null) -> Variant:
	return values.get(section, {}).get(key, fallback)

func set_value(section: String, key: String, v: Variant) -> void:
	values[section][key] = v
	if section == "graphics" and key == "preset" and PRESETS.has(v):
		values.graphics.merge(fit(v, _pixels()), true)
	elif section == "graphics" and key in PRESETS.high:
		values.graphics.preset = "custom"
	if section == "graphics":
		apply_graphics()
	elif section == "display":
		apply_display()
	elif section == "controls" and key == "bindings":
		Controls.install(v)
	changed.emit(section, key)

func save() -> void:
	var f := ConfigFile.new()
	for s: String in values:
		for k: String in values[s]:
			f.set_value(s, k, values[s][k])
	f.set_value("start", "picked", true)
	f.set_value("start", "format", FORMAT)
	f.save(_path())

static func _path() -> String:
	return TEST_PATH if DisplayServer.get_name() == "headless" or OS.has_environment("RTR_DEV") else PATH

func reset(section: String) -> void:
	values[section] = DEFAULTS[section].duplicate(true)
	if section == "graphics" and DisplayServer.get_name() != "headless":
		values.graphics.merge(pick(RenderingServer.get_video_adapter_type(), _pixels()), true)
	if section == "controls":
		Controls.install({})
	apply_display()
	apply_graphics()
	changed.emit(section, "")

# ---------- applying ----------

func apply_display() -> void:
	if DisplayServer.get_name() == "headless" or OS.has_feature("editor_runtime_embedded") or OS.has_environment("RTR_DEV"):
		return
	var d: Dictionary = values.display
	var w := get_window()
	if d.screen < DisplayServer.get_screen_count() and w.current_screen != d.screen:
		w.current_screen = d.screen
	match d.mode:
		"fullscreen":
			w.mode = Window.MODE_EXCLUSIVE_FULLSCREEN
		"borderless":
			w.mode = Window.MODE_FULLSCREEN
		_:
			w.mode = Window.MODE_WINDOWED
			w.borderless = false
			var room := DisplayServer.screen_get_usable_rect(w.current_screen)
			var want := Vector2i(d.width, d.height) if d.width > 0 else Vector2i(1600, 900)
			w.size = want.min(room.size)
			w.position = room.position + (room.size - w.size) / 2
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_ENABLED if d.vsync else DisplayServer.VSYNC_DISABLED)
	Engine.max_fps = int(d.max_fps)
	w.content_scale_factor = clampf(d.ui_scale, 0.75, 1.6)

## OpenGL, the way out for computers that cannot do the full graphics. It draws everything once more for every lamp that throws shadows: in the garage that
## was three quarters of the time, 15 pictures a second instead of 55. So only the sun throws shadows there, and cars get a soft patch (CarShade).
func plain() -> bool:
	return RenderingServer.get_current_rendering_method() == "gl_compatibility"

func _plain_lamp(l: Light3D) -> void:
	if l is DirectionalLight3D:
		return
	l.shadow_enabled = false
	if l.name.begins_with("light_wall_lamp"): # they hang outside, and nothing stops them at the wall now: not onto the floor in there
		l.light_cull_mask &= ~2

func apply_graphics() -> void:
	if DisplayServer.get_name() == "headless" or not is_inside_tree():
		return
	var g: Dictionary = values.graphics
	var v := get_viewport()
	var rebuilt: bool = g.aa == "fsr2" and g.render_scale <= 1.0
	v.scaling_3d_mode = Viewport.SCALING_3D_MODE_FSR2 if rebuilt else (Viewport.SCALING_3D_MODE_FSR if g.render_scale < 0.99 else Viewport.SCALING_3D_MODE_BILINEAR)
	pace.again()
	_scale()
	v.fsr_sharpness = clampf(1.0 - g.sharpness * 2.0, 0.0, 2.0)
	v.msaa_3d = {"msaa2": Viewport.MSAA_2X, "msaa4": Viewport.MSAA_4X}.get(g.aa, Viewport.MSAA_DISABLED)
	v.screen_space_aa = {"fxaa": Viewport.SCREEN_SPACE_AA_FXAA, "smaa": Viewport.SCREEN_SPACE_AA_SMAA, "msaa2": Viewport.SCREEN_SPACE_AA_SMAA, "fsr2": Viewport.SCREEN_SPACE_AA_DISABLED if rebuilt else Viewport.SCREEN_SPACE_AA_SMAA}.get(g.aa, Viewport.SCREEN_SPACE_AA_DISABLED)
	v.use_taa = g.aa == "taa"
	v.use_debanding = true
	v.positional_shadow_atlas_size = [1024, 2048, 4096, 8192][g.shadows]
	v.mesh_lod_threshold = [3.0, 1.8, 1.0, 0.6][g.detail]
	RenderingServer.directional_shadow_atlas_set_size([2048, 2048, 4096, 8192][g.shadows], true)
	var q: int = [RenderingServer.SHADOW_QUALITY_HARD, RenderingServer.SHADOW_QUALITY_SOFT_LOW, RenderingServer.SHADOW_QUALITY_SOFT_MEDIUM, RenderingServer.SHADOW_QUALITY_SOFT_HIGH][g.shadows]
	RenderingServer.directional_soft_shadow_filter_set_quality(q)
	RenderingServer.positional_soft_shadow_filter_set_quality(q)
	RenderingServer.environment_set_ssao_quality([RenderingServer.ENV_SSAO_QUALITY_LOW, RenderingServer.ENV_SSAO_QUALITY_MEDIUM, RenderingServer.ENV_SSAO_QUALITY_HIGH][g.ssao], true, 0.5, 2, 50.0, 300.0)
	RenderingServer.environment_set_ssil_quality(RenderingServer.ENV_SSIL_QUALITY_MEDIUM, true, 0.5, 4, 50.0, 300.0)
	RenderingServer.gi_set_use_half_resolution(g.gi < 2)
	for n: Node3D in get_tree().get_nodes_in_group("light_grid"):
		n.visible = g.gi > 0
	for n in get_tree().get_nodes_in_group("world_env"):
		_environment(n)

## Scenes describe the light they want. Settings only takes away what the player's PC should not pay for.
func _environment(n: Node) -> void:
	if not (n is WorldEnvironment) or n.environment == null:
		return
	if not n.is_in_group("world_env"):
		n.add_to_group("world_env")
	var e: Environment = n.environment
	if not n.has_meta("wants"):
		n.set_meta("wants", {"sdfgi": e.sdfgi_enabled, "ssao": e.ssao_enabled, "ssil": e.ssil_enabled, "ssr": e.ssr_enabled, "fog": e.volumetric_fog_enabled, "glow": e.glow_enabled, "exposure": e.tonemap_exposure})
	var want: Dictionary = n.get_meta("wants")
	var g: Dictionary = values.graphics
	e.sdfgi_enabled = want.sdfgi and g.gi > 0
	e.ssao_enabled = want.ssao and g.ssao > 0
	e.ssil_enabled = want.ssil and g.ssil > 0
	e.ssr_enabled = want.ssr and g.ssr > 0
	e.volumetric_fog_enabled = want.fog and g.fog > 0
	e.glow_enabled = want.glow and g.glow
	e.tonemap_exposure = want.exposure * clampf(g.brightness, 0.6, 1.6)
