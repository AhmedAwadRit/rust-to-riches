extends "res://tests/mech/base.gd"
## The finished game's own check has to notice a picture with nothing on it: a Mac handed out two of those and still got "all good".

func test_a_black_picture_is_noticed() -> void:
	var check: Script = load("res://main/self_check.gd")
	var p := Image.create_empty(320, 200, false, Image.FORMAT_RGB8)
	T.check(check._black(p), "nothing on it")
	T.check(check._black(null), "no picture at all")
	p.fill_rect(Rect2i(150, 90, 12, 8), Color.WHITE)
	T.check(not check._black(p), "a logo on black is something")
