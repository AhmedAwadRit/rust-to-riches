extends RefCounted
## An umbrella that is knocked out of somebody's hand comes down, lies on its rim and stays there.

const T := preload("res://tests/t.gd")

func _fly(push: Vector3, ground := 0.0, dt := 1.0 / 60.0) -> Umbrellas.Loose:
	var l := Umbrellas.Loose.new(Vector3(0, ground + 1.2, 0), push, ground)
	for i in int(6.0 / dt):
		l.fly(dt, null)
		T.check(l.at.y >= ground + Umbrellas.Loose.rest(l.lean) - 0.001, "never in the ground")
	return l

func test_it_lies_on_its_rim() -> void:
	for push: Vector3 in [Vector3(3.5, 0, 0), Vector3(0, 0, -4.6), Vector3(-1, 0, 1), Vector3.ZERO]:
		var l := _fly(push, 6.0)
		T.check(l.lies, "it has come to rest after %s" % push)
		T.near(l.lean, Umbrellas.LYING, "on its side", 0.001)
		var far := Vector2(l.at.x, l.at.z).length()
		T.check(far < 2.5, "not far away: %.2f m" % far)
		if push.length() > 3.0:
			T.check(far > 0.6 and Vector3(l.at.x, 0, l.at.z).normalized().dot(push.normalized()) > 0.99, "where it was pushed: %.2f m" % far)
		# Rim and handle touch the ground together, and the cloth is on the side it fell to.
		var b := l.pose()
		var side := b.inverse() * l.way
		side = Vector3(side.x, 0, side.z).normalized()
		var rim := l.at + b * (side * Umbrellas.RIM.x + Vector3.UP * Umbrellas.RIM.y)
		var end := l.at + b * (Vector3.DOWN * Umbrellas.CROOK)
		T.near(rim.y, 6.0, "the rim is on the ground", 0.02)
		T.near(end.y, 6.0, "the handle too", 0.02)

func test_slow_pictures_do_not_matter() -> void:
	var a := _fly(Vector3(3.5, 0, 0), 0.0, 1.0 / 144.0)
	var b := _fly(Vector3(3.5, 0, 0), 0.0, 1.0 / 20.0)
	T.check(a.at.distance_to(b.at) < 0.35, "the same place at 144 and at 20 pictures a second: %s, %s" % [a.at, b.at])

func test_the_measures_fit_the_model() -> void:
	var m := Umbrellas._build(Color.RED, Color.WHITE)
	var box := m.get_aabb()
	T.near(box.end.x, Umbrellas.RIM.x, "the rim is that far out", 0.03)
	T.near(box.position.y, -Umbrellas.CROOK, "the handle ends there", 0.015)
