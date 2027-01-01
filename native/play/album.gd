class_name Album
extends Node
## Two pictures of every car you flip, from the same side: how you found it and how it left. Both come up at the sale, the last ones hang on the
## board in the office, and all of them are in the album.
## The real car is photographed where it stands, while the screen is dark anyway: at the seller's once you have paid, and in front of the garage
## once the buyer sits in it.
##   Game.extra.album: {n: last number, open: {car id: number}, sold: [{n, name, day, had (days), buyer, price, spent, profit}]}

const BOARD := "office_things/notice_board"
const HANG := 8                ## this many hang on the board
const MOST := 60               ## and this many stay in the album
const PRINT := Vector2(0.222, 0.172)
const PAPER := Color("f1ece0")

var main: Node
var photos: Photos
var _kept := {}                ## "7_a": Texture2D. a: as found, b: as it left
var _prints: Array[Node3D] = []
var _face: Node3D              ## the front of the board: the model looks the other way

func _book() -> Dictionary:
	return Game.extra.get_or_add("album", {"n": 0, "open": {}, "sold": []})

## A practice garage and free play are never saved, and neither are their pictures.
func _folder() -> String:
	return "" if Game.free or Game.practice else "%s/%s_photos" % [Saves.folder, Game.id.validate_filename()]

# ---------- taking them ----------

## Cars that are yours and have no picture yet. Wait for it: a picture takes two frames.
func found(cars: Array) -> void:
	for c: Variant in cars:
		if not is_instance_valid(c) or not Game.g.cars.any(func(x: Dictionary) -> bool: return x.id == c.car.id) or _book().open.has(c.car.id):
			continue
		var b := _book()
		b.n = int(b.n) + 1
		b.open[c.car.id] = b.n
		keep(b.n, "a", await _shoot(c))

## It is about to leave for good.
func leaves(c: Car) -> void:
	if not _book().open.has(c.car.id):
		await found([c]) # bought before there was an album, and never photographed
	if _book().open.has(c.car.id):
		keep(_book().open[c.car.id], "b", await _shoot(c))

func _shoot(c: Car) -> Image:
	if photos == null or DisplayServer.get_name() == "headless":
		return null
	c.shut_all(true)
	c.reset_physics_interpolation()
	for i in 2: # a lid is drawn where it was until the next step of the physics
		await get_tree().physics_frame
	return await photos.of(c)

func keep(n: int, which: String, im: Image) -> void:
	if im == null or im.is_empty():
		return
	var id := "%d_%s" % [n, which]
	_kept[id] = ImageTexture.create_from_image(im)
	var f := _folder()
	if f:
		DirAccess.make_dir_recursive_absolute(f)
		im.save_jpg("%s/%s.jpg" % [f, id], 0.88)

func picture(n: int, which: String) -> Texture2D:
	var id := "%d_%s" % [n, which]
	if not _kept.has(id):
		var p := "%s/%s.jpg" % [_folder(), id]
		var im: Image = Image.load_from_file(p) if _folder() and FileAccess.file_exists(p) else null
		_kept[id] = ImageTexture.create_from_image(im) if im else null
	return _kept[id]

# ---------- the book ----------

## The sale is done. Writes it down and puts both pictures into what the sale screen gets.
func sold(car: Dictionary, s: Dictionary) -> Dictionary:
	var b := _book()
	if not b.open.has(car.id):
		return s
	var n := int(b.open[car.id])
	b.open.erase(car.id)
	b.sold.append({"n": n, "name": s.car, "day": Game.g.day, "had": maxi(0, int(Game.g.day) - int(car.get("boughtDay", Game.g.day))), "buyer": s.buyer, "price": s.price, "spent": s.price - s.profit, "profit": s.profit})
	while b.sold.size() > MOST:
		b.sold.pop_front()
	s.before = picture(n, "a")
	s.after = picture(n, "b")
	tidy()
	hang()
	Game.save()
	return s

## For the screen: the newest first.
func pages() -> Array:
	var out: Array = _book().sold.duplicate(true)
	out.reverse()
	for p: Dictionary in out:
		p.before = picture(p.n, "a")
		p.after = picture(p.n, "b")
	return out

## Throws away pictures of cars that are neither here nor in the album: scrapped ones, and those of a career that had the same number.
func tidy() -> void:
	var b := _book()
	for id: String in b.open.keys():
		if not Game.g.cars.any(func(x: Dictionary) -> bool: return x.id == id):
			b.open.erase(id)
	var here := {}
	for n: Variant in b.open.values() + b.sold.map(func(s: Dictionary) -> Variant: return s.n):
		here["%d_a" % n] = true
		here["%d_b" % n] = true
	for id: String in _kept.keys():
		if not here.has(id):
			_kept.erase(id)
	var f := _folder()
	if f and DirAccess.dir_exists_absolute(f):
		for p in DirAccess.get_files_at(f):
			if p.ends_with(".jpg") and not here.has(p.get_basename()):
				DirAccess.remove_absolute("%s/%s" % [f, p])

# ---------- the board in the office ----------

func open() -> void:
	tidy()
	var board := _board()
	if board and not board.is_in_group("interact"):
		Interact.mark(board, "notice_board", "Photo board", "Look at")
		var body := StaticBody3D.new()
		body.collision_layer = 2 # only for the hands
		body.collision_mask = 0
		var shape := CollisionShape3D.new()
		var box := BoxShape3D.new()
		box.size = Vector3(1.03, 0.69, 0.04)
		shape.shape = box
		body.add_child(shape)
		board.add_child(body)
		var face := Node3D.new()
		face.name = "photos"
		face.rotation.y = PI
		board.add_child(face)
	_face = board.get_node("photos") if board else null # the garage stays when another career begins
	hang()

func _board() -> Node3D:
	return main.garage.get_node_or_null(BOARD) if main and main.get("garage") else null

## The newest at the top left, a little crooked, each with what the car made.
func hang() -> void:
	_prints.clear()
	if not is_instance_valid(_face):
		return
	for p in _face.get_children():
		p.queue_free()
	var list: Array = _book().sold.slice(-HANG)
	list.reverse()
	for i in list.size():
		var t := picture(list[i].n, "b")
		if t == null:
			continue
		var p := _print(t, list[i])
		_face.add_child(p)
		var luck := SimRng.make(int(list[i].n) * 131 + 7)
		p.position = Vector3((i % 4 - 1.5) * 0.243 + luck.whole(-5, 5) * 0.001, (0.5 - i / 4) * 0.3 + 0.012 + luck.whole(-8, 8) * 0.001, 0.034 + i * 0.0006)
		p.rotation.z = deg_to_rad(luck.whole(-35, 35) * 0.1)
		_prints.append(p)

func _print(t: Texture2D, s: Dictionary) -> Node3D:
	var root := Node3D.new()
	root.name = "print"
	var wide := PRINT.x - 0.016
	root.add_child(_sheet(PRINT, null, Vector3.ZERO))
	var tall := wide * Photos.SIZE.y / Photos.SIZE.x
	root.add_child(_sheet(Vector2(wide, tall), t, Vector3(0, PRINT.y * 0.5 - 0.008 - tall * 0.5, 0.0004)))
	var l := Label3D.new()
	l.text = "%s  %s" % [s.name, Look.money(s.profit, true) if s.profit >= 0 else "lost " + Look.money(absf(s.profit))] # a minus is lost from two steps away
	l.font = Look.font("strong")
	l.font_size = 26 # about as many dots as it has on the screen: more of them, and thin strokes break up
	l.pixel_size = minf(0.00056, (wide - 0.006) / l.font.get_string_size(l.text, HORIZONTAL_ALIGNMENT_LEFT, -1, 26).x) # long names get smaller
	l.outline_size = 0
	l.modulate = Color("2b2722") if s.profit >= 0 else Color("9b2f22")
	l.shaded = true
	l.position = Vector3(0, -PRINT.y * 0.5 + 0.0125, 0.0006)
	root.add_child(l)
	var pin := MeshInstance3D.new()
	var ball := SphereMesh.new()
	ball.radius = 0.0055
	ball.height = 0.009
	ball.radial_segments = 12
	ball.rings = 6
	var red := StandardMaterial3D.new()
	red.albedo_color = Color("b3392c") if s.profit >= 0 else Color("3c4a55")
	red.roughness = 0.35
	pin.mesh = ball
	pin.material_override = red
	pin.position = Vector3(0, PRINT.y * 0.5 - 0.006, 0.003)
	root.add_child(pin)
	for g: GeometryInstance3D in root.find_children("*", "GeometryInstance3D", true, false):
		g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		g.layers = 2
		g.visibility_range_end = 9.0
	return root

func _sheet(size: Vector2, t: Texture2D, at: Vector3) -> MeshInstance3D:
	var m := MeshInstance3D.new()
	var q := QuadMesh.new()
	q.size = size
	m.mesh = q
	var mat := StandardMaterial3D.new()
	mat.roughness = 0.42 if t else 0.8
	mat.albedo_color = Color.WHITE if t else PAPER
	if t:
		var im := t.get_image()
		im.generate_mipmaps() # a small picture seen from the door would glitter
		mat.albedo_texture = ImageTexture.create_from_image(im)
		mat.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	m.material_override = mat
	m.position = at
	return m
