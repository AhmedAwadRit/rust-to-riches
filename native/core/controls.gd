class_name Controls
## Every input action, with keyboard, mouse and controller defaults. Rebinding writes to Settings.

const K := "key"
const M := "mouse"
const B := "pad"
const A := "axis"

## The mouse, caught or free. A test catches it only in its own mind, with the same effect on the game: somebody may be working at this computer.
static var mouse := Input.MOUSE_MODE_VISIBLE:
	set(v):
		mouse = v
		if not _tested:
			Input.mouse_mode = v
	get:
		return mouse if _tested else Input.mouse_mode
static var _tested := OS.has_environment("RTR_DEV") or DisplayServer.get_name() == "headless" or "--check" in OS.get_cmdline_user_args()

## action: [label, group, default events]
const ACTIONS := {
	"move_forward": ["Walk forward", "Moving", [[K, KEY_W], [A, JOY_AXIS_LEFT_Y, -1.0]]],
	"move_back": ["Walk back", "Moving", [[K, KEY_S], [A, JOY_AXIS_LEFT_Y, 1.0]]],
	"move_left": ["Step left", "Moving", [[K, KEY_A], [A, JOY_AXIS_LEFT_X, -1.0]]],
	"move_right": ["Step right", "Moving", [[K, KEY_D], [A, JOY_AXIS_LEFT_X, 1.0]]],
	"look_up": ["Look up", "Looking", [[A, JOY_AXIS_RIGHT_Y, -1.0]]],
	"look_down": ["Look down", "Looking", [[A, JOY_AXIS_RIGHT_Y, 1.0]]],
	"look_left": ["Look left", "Looking", [[A, JOY_AXIS_RIGHT_X, -1.0]]],
	"look_right": ["Look right", "Looking", [[A, JOY_AXIS_RIGHT_X, 1.0]]],
	"sprint": ["Run", "Moving", [[K, KEY_SHIFT], [B, JOY_BUTTON_LEFT_STICK]]],
	"crouch": ["Crouch", "Moving", [[K, KEY_CTRL], [K, KEY_C], [B, JOY_BUTTON_B]]],
	"interact": ["Use what you look at", "Hands", [[K, KEY_E], [B, JOY_BUTTON_A]]],
	"use": ["Work the tool in your hand", "Hands", [[M, MOUSE_BUTTON_LEFT], [A, JOY_AXIS_TRIGGER_RIGHT, 1.0]]],
	"alt": ["Other hand", "Hands", [[M, MOUSE_BUTTON_RIGHT], [A, JOY_AXIS_TRIGGER_LEFT, 1.0]]],
	"inspect": ["Look closely", "Hands", [[K, KEY_F], [B, JOY_BUTTON_Y]]],
	"rotate_part": ["Turn what you hold", "Hands", [[K, KEY_R], [B, JOY_BUTTON_X]]],
	"next_job": ["Hint: what to do next", "Hands", [[K, KEY_H], [K, KEY_Q], [B, JOY_BUTTON_RIGHT_STICK]]],
	"punch": ["Throw a punch", "Hands", [[K, KEY_G], [B, JOY_BUTTON_BACK]]],
	"tool_next": ["Next tool", "Hands", [[M, MOUSE_BUTTON_WHEEL_UP], [B, JOY_BUTTON_RIGHT_SHOULDER]]],
	"tool_prev": ["Previous tool", "Hands", [[M, MOUSE_BUTTON_WHEEL_DOWN], [B, JOY_BUTTON_LEFT_SHOULDER]]],
	"size_up": ["Bigger socket", "Hands", [[K, KEY_X], [B, JOY_BUTTON_DPAD_RIGHT]]],
	"size_down": ["Smaller socket", "Hands", [[K, KEY_Z], [B, JOY_BUTTON_DPAD_DOWN]]], # left is the parts store there
	"tool_wheel": ["Open the toolbox", "Hands", [[K, KEY_TAB], [B, JOY_BUTTON_DPAD_UP]]],
	"notebook": ["Notebook", "Screens", [[K, KEY_N], [B, JOY_BUTTON_DPAD_LEFT]]],
	"flashlight": ["Flashlight", "Hands", [[K, KEY_L], [B, JOY_BUTTON_DPAD_DOWN]]],
	"legend": ["Show or hide the list of keys", "Screens", [[K, KEY_F1]]],
	"gas": ["Accelerator", "Driving", [[K, KEY_W], [A, JOY_AXIS_TRIGGER_RIGHT, 1.0]]],
	"brake": ["Brake, and reverse", "Driving", [[K, KEY_S], [A, JOY_AXIS_TRIGGER_LEFT, 1.0]]],
	"steer_left": ["Steer left", "Driving", [[K, KEY_A], [A, JOY_AXIS_LEFT_X, -1.0]]],
	"steer_right": ["Steer right", "Driving", [[K, KEY_D], [A, JOY_AXIS_LEFT_X, 1.0]]],
	"horn": ["Horn", "Driving", [[K, KEY_H], [B, JOY_BUTTON_LEFT_STICK]]],
	"handbrake": ["Handbrake", "Driving", [[K, KEY_SPACE], [B, JOY_BUTTON_X]]],
	"signal_left": ["Turn signal left", "Driving", [[K, KEY_Z], [B, JOY_BUTTON_LEFT_SHOULDER]]],
	"signal_right": ["Turn signal right", "Driving", [[K, KEY_X], [B, JOY_BUTTON_RIGHT_SHOULDER]]],
	"wipers": ["Wipers", "Driving", [[K, KEY_V], [B, JOY_BUTTON_DPAD_RIGHT]]],
	"window": ["The window you face", "Driving", [[K, KEY_B], [B, JOY_BUTTON_RIGHT_STICK]]],
	"cancel": ["Back, or pause", "Screens", [[K, KEY_ESCAPE], [B, JOY_BUTTON_START]]],
}

static func event(d: Array) -> InputEvent:
	match d[0]:
		K:
			var e := InputEventKey.new()
			e.physical_keycode = int(d[1]) as Key
			return e
		M:
			var e := InputEventMouseButton.new()
			e.button_index = int(d[1]) as MouseButton
			return e
		B:
			var e := InputEventJoypadButton.new()
			e.device = -1 # any controller, not only the first one
			e.button_index = int(d[1]) as JoyButton
			return e
		_:
			var e := InputEventJoypadMotion.new()
			e.device = -1
			e.axis = int(d[1]) as JoyAxis
			e.axis_value = float(d[2])
			return e

## Driving had no keys of its own at first. Whoever changed the walking keys back then drives with those.
const LIKE := {"gas": "move_forward", "brake": "move_back", "steer_left": "move_left", "steer_right": "move_right"}

## What an action is on: the player's own choice, or what it comes with.
static func events(action: String, custom: Dictionary) -> Array:
	if custom.has(action):
		return custom[action]
	var own: Array = ACTIONS[action][2]
	var like: Variant = custom.get(LIKE.get(action, ""))
	if like == null:
		return own
	var pad := func(d: Array) -> bool: return d[0] == B or d[0] == A
	return (like as Array).filter(func(d: Array) -> bool: return not pad.call(d)) + own.filter(pad)

## The engine's menus know the D-pad and the stick of a controller, but no button that says yes and none that goes back.
const MENUS := {"ui_accept": JOY_BUTTON_A, "ui_cancel": JOY_BUTTON_B}

## Fills the InputMap. `custom` maps an action to its own list of events, as saved by Settings.
static func install(custom: Dictionary) -> void:
	for action: String in MENUS:
		var e := event([B, MENUS[action]])
		if not InputMap.action_has_event(action, e):
			InputMap.action_add_event(action, e)
	for action: String in ACTIONS:
		if InputMap.has_action(action):
			InputMap.erase_action(action)
		InputMap.add_action(action, 0.25)
		for d: Array in events(action, custom):
			InputMap.action_add_event(action, event(d))

## The words for a prompt: "E", "Left mouse", "Right trigger". Follows whichever device was used last.
static func words(action: String, pad: bool) -> String:
	for e in InputMap.action_get_events(action):
		if pad and e is InputEventJoypadButton:
			return PAD_NAMES.get(e.button_index, "Button %d" % e.button_index)
		if pad and e is InputEventJoypadMotion:
			return AXIS_NAMES.get(e.axis, "Stick")
		if not pad and e is InputEventKey:
			return OS.get_keycode_string(DisplayServer.keyboard_get_keycode_from_physical(e.physical_keycode) if DisplayServer.get_name() != "headless" else e.physical_keycode)
		if not pad and e is InputEventMouseButton:
			return MOUSE_NAMES.get(e.button_index, "Mouse %d" % e.button_index)
	return ""

const PAD_NAMES := {JOY_BUTTON_A: "A", JOY_BUTTON_B: "B", JOY_BUTTON_X: "X", JOY_BUTTON_Y: "Y", JOY_BUTTON_LEFT_SHOULDER: "LB", JOY_BUTTON_RIGHT_SHOULDER: "RB",
	JOY_BUTTON_START: "Menu", JOY_BUTTON_BACK: "View", JOY_BUTTON_LEFT_STICK: "Left stick", JOY_BUTTON_RIGHT_STICK: "Right stick", JOY_BUTTON_DPAD_UP: "D-pad up", JOY_BUTTON_DPAD_DOWN: "D-pad down", JOY_BUTTON_DPAD_LEFT: "D-pad left", JOY_BUTTON_DPAD_RIGHT: "D-pad right"}
const AXIS_NAMES := {JOY_AXIS_TRIGGER_LEFT: "LT", JOY_AXIS_TRIGGER_RIGHT: "RT", JOY_AXIS_LEFT_X: "Left stick", JOY_AXIS_LEFT_Y: "Left stick", JOY_AXIS_RIGHT_X: "Right stick", JOY_AXIS_RIGHT_Y: "Right stick"}
const MOUSE_NAMES := {MOUSE_BUTTON_LEFT: "Left mouse", MOUSE_BUTTON_RIGHT: "Right mouse", MOUSE_BUTTON_MIDDLE: "Middle mouse", MOUSE_BUTTON_WHEEL_UP: "Wheel up", MOUSE_BUTTON_WHEEL_DOWN: "Wheel down"}
