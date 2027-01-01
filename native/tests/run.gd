extends SceneTree
## Runs every test in the project: bash native/tools/gd.sh --headless -s res://tests/run.gd
## One folder or file: ... -s res://tests/run.gd -- sim        ... -- test_golden
## Single tests of it: ... -- test_seat_controls only=test_the_window_you_face
##
## A test is a method that starts with test_, in a script called test_*.gd that extends RefCounted. It reports through tests/t.gd.
## An error in the script itself also counts as a failure. Without that a test that crashes halfway would look fine.

const T := preload("res://tests/t.gd")

## Hears the script errors that Godot only prints.
class Ear extends Logger:
	var heard: Array[String] = []

	func _log_error(_function: String, file: String, line: int, code: String, rationale: String, _editor_notify: bool, error_type: int, _backtraces: Array[ScriptBacktrace]) -> void:
		if error_type == ERROR_TYPE_SCRIPT:
			heard.append("%s (%s:%d)" % [rationale if rationale else code, file, line])

func _initialize() -> void:
	_run.call_deferred()

func _run() -> void:
	var ear := Ear.new()
	OS.add_logger(ear)
	var want: Array[String] = []
	var only: Array[String] = []
	for a in OS.get_cmdline_user_args():
		if a.begins_with("only="):
			only.append(a.trim_prefix("only="))
		else:
			want.append(a)
	var passed := 0
	var failed := 0
	var files := _find("res://tests")
	for path in files:
		if want and not want.any(func(w: String) -> bool: return ("/%s/" % w) in path or path.get_file().trim_suffix(".gd") == w):
			continue
		var script: GDScript = load(path)
		if script == null or not script.can_instantiate():
			print("FAIL %s: does not compile" % path.trim_prefix("res://tests/"))
			failed += 1
			continue
		var settings := root.get_node_or_null("Settings")
		if settings: # the tests for the hands turn every bolt themselves. Those for the simple way say so
			settings.values.gameplay.wrench = "manual" if "/mech/" in path else "simple"
		var test: Object = script.new()
		for m in script.get_script_method_list():
			if not m.name.begins_with("test_") or only and m.name not in only:
				continue
			T.failed.clear()
			ear.heard.clear()
			await test.call(m.name)
			var wrong: Array[String] = T.failed + ear.heard
			if wrong:
				failed += 1
				for more in wrong.slice(1) if OS.has_environment("RTR_ALL") else []:
					print("     also: ", more)
				print("FAIL %s %s: %s%s" % [path.trim_prefix("res://tests/"), m.name, wrong[0], " (and %d more)" % (wrong.size() - 1) if wrong.size() > 1 else ""])
			else:
				passed += 1
	print("%d checks" % T.checks)
	print("pass %d fail %d" % [passed, failed])
	quit(1 if failed or passed == 0 else 0)

func _find(dir: String) -> Array[String]:
	var out: Array[String] = []
	for f in DirAccess.get_files_at(dir):
		if f.begins_with("test_") and f.ends_with(".gd"):
			out.append(dir + "/" + f)
	for d in DirAccess.get_directories_at(dir):
		out.append_array(_find(dir + "/" + d))
	return out
