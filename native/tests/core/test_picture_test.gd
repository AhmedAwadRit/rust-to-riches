extends RefCounted
## The game tells a right picture from a torn one. Whether the card draws it right, tests/core/picture_here.gd looks.

const T := preload("res://tests/t.gd")

func test_knows_a_right_picture() -> void:
	var p := _drawn(func(at: Vector2) -> Vector2: return at)
	T.check(PictureTest.wrong_share(p) == 0.0, "as it should be: %.3f" % PictureTest.wrong_share(p))
	T.check(PictureTest.wrong_share(_drawn(func(at: Vector2) -> Vector2: return at + Vector2(0.03, 0.0))) < PictureTest.MOST, "a pixel to the side is no harm")

func test_knows_a_torn_one() -> void:
	T.check(PictureTest.wrong_share(null) == 1.0, "no picture at all")
	T.check(PictureTest.wrong_share(_drawn(func(_at: Vector2) -> Vector2: return Vector2.ONE * 9.0)) > PictureTest.MOST, "black")
	T.check(PictureTest.wrong_share(_drawn(func(at: Vector2) -> Vector2: return Vector2(-at.x, at.y))) > PictureTest.MOST, "the two have changed places")
	T.check(PictureTest.wrong_share(_drawn(func(at: Vector2) -> Vector2: return at + Vector2(at.y * 0.6, 0.0))) > PictureTest.MOST, "pulled askew")
	var half := _drawn(func(at: Vector2) -> Vector2: return at if at.y < 0.1 else Vector2.ONE * 9.0)
	T.check(PictureTest.wrong_share(half) > PictureTest.MOST, "the lower half is missing: %.3f" % PictureTest.wrong_share(half))

func _drawn(where: Callable) -> Image:
	var p := Image.create(PictureTest.SIZE, PictureTest.SIZE, false, Image.FORMAT_RGBA8)
	for y in PictureTest.SIZE:
		for x in PictureTest.SIZE:
			var at: Vector2 = where.call((Vector2(x, y) + Vector2(0.5, 0.5)) / PictureTest.SIZE * PictureTest.WIDE - Vector2.ONE * PictureTest.WIDE * 0.5)
			var c := Color.BLACK
			if maxf(absf(at.x + 1.0), absf(at.y)) < 0.7:
				c = Color.RED
			elif at.distance_to(Vector2(1.0, 0.0)) < 0.7:
				c = Color.GREEN
			p.set_pixel(x, y, c)
	return p
