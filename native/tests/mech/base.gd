extends RefCounted
## Shorthand for the tests in this folder.

const T := preload("res://tests/t.gd")

func ok(v: bool, message := "") -> bool:
	return T.check(v, message)

func eq(got: Variant, want: Variant, message := "") -> bool:
	return T.check(got == want, "%s: got %s, wanted %s" % [message, got, want])

static func tree() -> SceneTree:
	return Engine.get_main_loop() as SceneTree
