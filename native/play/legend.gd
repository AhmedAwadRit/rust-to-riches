class_name Legend
## The keys that do something right now, for the list on the screen. The key names come from the player's own settings.

const WALK := "move_forward+move_left+move_back+move_right"

static func now(v: Viewing) -> Array:
	var main := v.main
	if v.driver.active:
		return SeatControls.keys(v.driver.car) if v.driver.car else []
	if v.busy: # what to press stands with the step, and while you only look there is nothing to press
		return [["cancel", "Stop"]] if v.meters.busy or v is Shop and v.lifting.busy else []
	if v is Shop and v.repair.work.active:
		return _work(v.repair.work)
	var out: Array = []
	var hand := v.in_hand()
	if hand == "magnet":
		out = [[WALK, "Slide the magnet along the paint"], ["tool_wheel", "Put it away, or another tool"]]
	elif hand:
		out = [["use", {"wash": "Hold to wash", "dent": "Hold on a dent"}.get(hand, "Hold to work on the metal")], ["tool_wheel", "Another tool, or empty hands"]]
	else:
		out = [["interact", "Use what you look at"], ["tool_wheel", "Tools"]]
	if v.nearest():
		out.append(["notebook", "What you know about this car"])
	out.append(["next_job", "Hint"])
	if hand == "":
		out.append_array([[WALK, "Walk"], ["sprint", "Run"], ["crouch", "Crouch"], ["flashlight", "Flashlight"]])
		if main.player.global_position.z > 0.0 or v is Visit:
			out.append(["punch", "Punch"])
	out.append(["cancel", "Menu"])
	return out

static func _work(w: WorkMode) -> Array:
	if w.simple():
		return [["use", "Click what glows"], ["alt", "Hold and look round"], ["tool_next", "Closer"], [WALK, "Move along the car"], ["next_job", "Show me what comes next"], ["cancel", "Step back"]]
	if w.inspect_open:
		return [["use", "Hold and turn it round"], ["inspect", "Put it back in your hand"], ["cancel", "Back"]]
	var out: Array = []
	if w.view.held != "":
		out = [["use", "Fit it at the lit place"], ["inspect", "Look at it closely"], ["interact", "Put it down"]]
	elif w.target.kind == "fastener":
		out = [["use", "Hold and turn: %s" % ("undo" if w.loosen else "do up")], ["rotate_part", "Turn the other way"], ["size_up+size_down", "Socket size"]]
	elif w.target.kind == "part":
		out = [["use", "Hold and pull it out" if w.asm.is_on(w.target.id) else "Pick it up"], ["interact", "Take what goes on next"]]
	elif w.target.kind == "face":
		out = [["use", "Hold and rub it clean"]]
	else:
		out = [["use", "Work on what you point at"], ["interact", "Take what goes on next"]]
	return out + [["next_job", "Show the next step"], ["tool_wheel", "Tools"], ["alt", "Hold and look round"], [WALK, "Move along the car"], ["notebook", "Order parts"], ["cancel", "Step back"]]
