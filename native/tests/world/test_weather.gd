extends RefCounted
## The weather of a day: always the same for the same career, in the right shares, and the ground dries out.

const T := preload("res://tests/t.gd")

func test_same_day_same_weather() -> void:
	for s in [0, 1, 7, 1798680720]:
		for d in range(1, 41):
			for h: float in [8.0, 11.3, 16.0]:
				T.check(Weather.at(s, d, h) == Weather.at(s, d, h), "seed %d day %d hour %.1f" % [s, d, h])
	var other := 0
	for d in range(9, 109):
		if Weather.sky_of(1, d) != Weather.sky_of(2, d):
			other += 1
	T.check(other > 20, "another career has other weather: %d of 100 days differ" % other)

func test_shares() -> void:
	for s in [3, 1234, 1798680720]:
		var n := [0, 0, 0]
		for d in range(1, 401):
			n[Weather.sky_of(s, d)] += 1
		T.check(n == [250, 100, 50], "of 400 days 5/8 clear, 2/8 overcast, 1/8 rain. Seed %d has %s" % [s, n])

func test_first_week() -> void:
	var fourth := 0
	for s in 200:
		for d in [1, 2, 3]:
			T.check(Weather.at(s * 977, d, 12.0) == Weather.FINE, "seed %d: day %d is clear" % [s * 977, d])
		var four := Weather.sky_of(s * 977, 4) == Weather.RAIN
		T.check(four or Weather.sky_of(s * 977, 5) == Weather.RAIN, "seed %d: rain on day 4 or 5" % (s * 977))
		fourth += 1 if four else 0
		T.check(Weather.at(s * 977, 4 if four else 5, 11.0).rain > 0.35, "seed %d: and it falls before noon" % (s * 977))
	T.check(fourth > 60 and fourth < 140, "not always the same of the two: %d of 200" % fourth)

func test_rain_comes_and_goes() -> void:
	var late := 0
	for d in range(1, 801):
		var p := Weather.plan(77, d)
		if p.sky != Weather.RAIN:
			continue
		late += 1 if p.to > 17.7 else 0
		T.check(p.to - p.from >= 3.5 and p.from >= 8.8 and p.to <= 21.5, "day %d: %.1f to %.1f" % [d, p.from, p.to])
		var before := Weather.at(77, d, p.from - 0.05)
		T.check(before.rain == 0.0 and before.wet == 0.0 and before.cloud > 0.9, "day %d: dry before, and the sky is shut" % d)
		var least := 1.0
		var h: float = p.from + 0.5
		while h < p.to - 0.5:
			least = minf(least, Weather.at(77, d, h).rain)
			h += 0.1
		T.check(least > 0.35, "day %d: it does not stop in between (%.2f)" % [d, least])
		T.check(Weather.at(77, d, p.from + Weather.SOAKS + 0.01).wet == 1.0, "day %d: soaked" % d)
	T.check(late > 15 and late < 60, "some of it falls when the lamps are on: %d of 100" % late)

func test_dries_out() -> void:
	for d in range(1, 801):
		var p := Weather.plan(5, d)
		if p.sky != Weather.RAIN:
			continue
		var was := 1.0
		for i in 13:
			var w := Weather.at(5, d, p.to + i * 0.25)
			T.check(w.rain == 0.0 and w.wet <= was, "day %d: no drop after %.1f, and drier every hour" % [d, p.to])
			was = w.wet
		T.near(Weather.at(5, d, p.to + 1.0).wet, 2.0 / 3.0, "an hour later", 0.01)
		T.near(was, 0.0, "dry after three hours", 0.001)
		T.check(Weather.at(5, d, p.to + 2.0).cloud < 0.4, "the sun is back")
		T.check(Weather.at(5, d + 1, 8.0).wet == 0.0, "the next morning is dry")

func test_light() -> void:
	var noon: Dictionary = (load("res://world/town/town.gd") as GDScript).sun_at(12.0)
	T.check(Weather.veil(noon, 0.0, 0.0) == noon, "a clear sky changes nothing")
	var shut := Weather.veil(noon, 0.95, 0.12)
	T.check(shut.strength == 0.0 and shut.day > noon.day * 0.85, "overcast: no sun, and still day")
	T.check(shut.sky.s < 0.09, "a gray sky, saturation %.2f" % shut.sky.s)
	T.check(Weather.veil(noon, 1.0, 0.85).day < shut.day, "rain is darker than cloud")
	T.near(Weather.veil(noon, 0.3, 0.0).strength, noon.strength, "broken cloud lets the sun through", 0.001)

func test_people_stay_home() -> void:
	T.check(StreetLife.in_rain(0.0) == 1.0, "nobody stays home for a dry day")
	T.check(StreetLife.in_rain(0.6) < 0.4 and StreetLife.in_rain(1.0) > 0.25, "in the rain a third is out")

## The picture that says when a blade passes: for a blade that turns round one end from flat to upright, a point halfway up its way must say so.
func test_wiper_map() -> void:
	var w := Blade.new()
	var map: Array = WetGlass.paint([w], Vector3.RIGHT, Vector3.UP)
	var img: Image = (map[0] as ImageTexture).get_image()
	for a: float in [15.0, 45.0, 75.0]:
		for r: float in [0.2, 0.35, 0.5]:
			var p := Vector3(cos(deg_to_rad(a)), sin(deg_to_rad(a)), 0.0) * r
			var c := _read(img, map, p)
			T.check(c.b > 0.7 and absf(c.r - a / 90.0) < 0.05, "at %.0f degrees, %.2f m out: says %.2f, covered %.2f" % [a, r, c.r, c.b])
	T.check(_read(img, map, Vector3(0.5, 0.5, 0.0)).b < 0.1, "and past the end of the blade it says nothing")
	w.bones.free()

func _read(img: Image, map: Array, p: Vector3) -> Color:
	var q := Vector4(p.x, p.y, p.z, 1.0)
	return img.get_pixel(clampi(int((map[1] as Vector4).dot(q) * img.get_width()), 0, img.get_width() - 1), clampi(int((map[2] as Vector4).dot(q) * img.get_height()), 0, img.get_height() - 1))

class Blade extends SeatControls.Wiper:
	func line(k: float) -> PackedVector3Array:
		var d := Vector3(cos(k * PI * 0.5), sin(k * PI * 0.5), 0.0)
		return PackedVector3Array([d * 0.12, d * 0.33, d * 0.55])
