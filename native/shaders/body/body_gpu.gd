class_name BodyGpu
extends RefCounted
## The state maps of one car in video memory, and the compute passes that work on them (surface.glsl).
## Same calls as BodyCpu. BodySurface picks one of the two and is what everybody else talks to.
## Runs on Godot's own rendering device, so the maps are used by the material directly and never travel to the CPU to be shown.

const TILE := 32
const PASSES: Array[String] = ["pad", "tiles", "score", "cut", "generate", "cull", "brush", "whole", "measure", "sum", "mip", "pack", "unpack"]
const R16 := RenderingDevice.DATA_FORMAT_R16G16B16A16_UNORM
const R8 := RenderingDevice.DATA_FORMAT_R8G8B8A8_UNORM

## Where everything sits, for one model at one size. Shared by all cars of that model.
class Place extends RefCounted:
	var at: RID
	var normal: RID
	var balls: RID
	var held: Array[RID] = []
	func _notification(what: int) -> void:
		if what == NOTIFICATION_PREDELETE:
			var d := RenderingServer.get_rendering_device()
			if d:
				for r in held:
					if r.is_valid():
						d.free_rid(r)

static var _shader := {}     # pass name -> shader
static var _pipe := {}       # pass name -> pipeline
static var _raster: RID
static var _white: RID
static var _sampler: RID

var rd: RenderingDevice
var size := 1024
var levels := 11
var layout: BodyLayout
var place: Place
var tex: Array[RID] = []                   # state_a, state_b, state_c
var maps: Array[Texture2DRD] = []          # the same three, for materials
var params := PackedByteArray()
var strokes := 0
var _held: Array[RID] = []
var _views := []                           # [map][level] -> view on one level
var _sets := {}                            # pass name -> uniform set
var _mip_sets: Array[RID] = []
var _work: RID
var _list: RID
var _params: RID
var _part: RID
var _total: RID
var _score: RID
var _reading := false

static func works() -> bool:
	return RenderingServer.get_rendering_device() != null

## Frees what all cars share. Only tests need it.
static func forget() -> void:
	var d := RenderingServer.get_rendering_device()
	if d:
		for k: String in _shader:
			d.free_rid(_shader[k])
		for r: RID in [_raster, _white, _sampler]:
			if r.is_valid():
				d.free_rid(r)
	_shader = {}; _pipe = {}; _raster = RID(); _white = RID(); _sampler = RID()

func _init(l: BodyLayout, across: int) -> void:
	rd = RenderingServer.get_rendering_device()
	layout = l
	size = across
	levels = int(log(size) / log(2)) + 1
	_load_shaders()
	for m in 3:
		var t := _texture(R8, size, levels, RenderingDevice.TEXTURE_USAGE_SAMPLING_BIT | RenderingDevice.TEXTURE_USAGE_STORAGE_BIT | RenderingDevice.TEXTURE_USAGE_CAN_COPY_FROM_BIT | RenderingDevice.TEXTURE_USAGE_CAN_COPY_TO_BIT)
		tex.append(t)
		_held.append(t)
		var v := []
		for i in levels:
			v.append(rd.texture_create_shared_from_slice(RDTextureView.new(), t, 0, i))
		_views.append(v)
		var show := Texture2DRD.new()
		show.texture_rd_rid = t
		maps.append(show)
	_work = _buffer(16 * 4 + 16 * 4 + 4096 * 4)
	_list = rd.storage_buffer_create(16 * 4 + 4096 * 4, PackedByteArray(), RenderingDevice.STORAGE_BUFFER_USAGE_DISPATCH_INDIRECT)
	_held.append(_list)
	_part = _buffer(4096 * 4 + tiles() * 16 * 4)
	_total = _buffer(16 * 4)
	params.resize(11 * 16)
	_params = rd.uniform_buffer_create(params.size())
	_held.append(_params)
	place = _place_of(l)
	if _sets.is_empty():
		_bind()

func _notification(what: int) -> void:
	if what == NOTIFICATION_PREDELETE and rd:
		for m in maps:
			m.texture_rd_rid = RID()
		for r in _held:                    # sets and views go with the textures they look at
			if r.is_valid():
				rd.free_rid(r)

func tiles() -> int:
	return (size / TILE) * (size / TILE)

func video_memory() -> int:
	return int(size * size * 4 * 3 * 1.334) + tiles() * 64 + 50000

# ---------------------------------------------------------------- building blocks
func _buffer(bytes: int) -> RID:
	var zero := PackedByteArray()
	zero.resize(bytes)
	var b := rd.storage_buffer_create(bytes, zero)
	_held.append(b)
	return b

func _texture(format: int, across: int, mips: int, usage: int) -> RID:
	var f := RDTextureFormat.new()
	f.format = format
	f.width = across
	f.height = across
	f.mipmaps = mips
	f.usage_bits = usage
	return rd.texture_create(f, RDTextureView.new())

static func _uniform(type: int, binding: int, ids: Array) -> RDUniform:
	var u := RDUniform.new()
	u.uniform_type = type as RenderingDevice.UniformType
	u.binding = binding
	for i: RID in ids:
		u.add_id(i)
	return u

func _load_shaders() -> void:
	if not _shader.is_empty():
		return
	var f: RDShaderFile = load("res://shaders/body/surface.glsl")
	for p in PASSES:
		var s := rd.shader_create_from_spirv(f.get_spirv(p), "body " + p)
		_shader[p] = s
		_pipe[p] = rd.compute_pipeline_create(s)
	_raster = rd.shader_create_from_spirv((load("res://shaders/body/layout.glsl") as RDShaderFile).get_spirv(), "body layout")
	var fmt := RDTextureFormat.new()
	fmt.format = R8
	fmt.width = 1
	fmt.height = 1
	fmt.usage_bits = RenderingDevice.TEXTURE_USAGE_SAMPLING_BIT
	_white = rd.texture_create(fmt, RDTextureView.new(), [PackedByteArray([0, 90, 255, 255])])
	var ss := RDSamplerState.new()
	ss.min_filter = RenderingDevice.SAMPLER_FILTER_LINEAR
	ss.mag_filter = RenderingDevice.SAMPLER_FILTER_LINEAR
	_sampler = rd.sampler_create(ss)

func _bind() -> void:
	var im := RenderingDevice.UNIFORM_TYPE_IMAGE
	var sb := RenderingDevice.UNIFORM_TYPE_STORAGE_BUFFER
	var mask := _white
	if layout.masks:
		var r := RenderingServer.texture_get_rd_texture(layout.masks.get_rid())
		if r.is_valid():
			mask = r
	if not _score.is_valid():
		_score = _texture(RenderingDevice.DATA_FORMAT_R32G32_SFLOAT, size, 1, RenderingDevice.TEXTURE_USAGE_STORAGE_BIT)
		_held.append(_score)
	var all: Array[RDUniform] = [
		_uniform(im, 0, [place.at]), _uniform(im, 1, [place.normal]), _uniform(im, 2, [_views[0][0]]), _uniform(im, 3, [_views[1][0]]), _uniform(im, 4, [_views[2][0]]),
		_uniform(sb, 5, [_work]), _uniform(sb, 6, [place.balls]), _uniform(sb, 7, [_list]), _uniform(RenderingDevice.UNIFORM_TYPE_UNIFORM_BUFFER, 8, [_params]),
		_uniform(im, 9, [_score]), _uniform(sb, 10, [_part]), _uniform(sb, 11, [_total]), _uniform(RenderingDevice.UNIFORM_TYPE_SAMPLER_WITH_TEXTURE, 12, [_sampler, mask]),
	]
	for p in PASSES:
		if p != "pad" and p != "mip":
			_sets[p] = rd.uniform_set_create(all, _shader[p], 0)
	_mip_sets.clear()
	for i in range(1, levels):
		_mip_sets.append(rd.uniform_set_create([
			_uniform(im, 0, [_views[0][i - 1], _views[1][i - 1], _views[2][i - 1]]),
			_uniform(im, 1, [_views[0][i], _views[1][i], _views[2][i]]), _uniform(sb, 2, [_list])], _shader.mip, 0))

# ---------------------------------------------------------------- where every texel sits
func _place_of(l: BodyLayout) -> Place:
	var kept: Dictionary = l.get_meta(&"gpu", {})
	if kept.has(size) and (kept[size] as WeakRef).get_ref():
		return kept[size].get_ref()
	var p := Place.new()
	var usage := RenderingDevice.TEXTURE_USAGE_STORAGE_BIT | RenderingDevice.TEXTURE_USAGE_COLOR_ATTACHMENT_BIT
	var a := [_texture(R16, size, 1, usage), _texture(R16, size, 1, usage)]
	var n := [_texture(R8, size, 1, usage), _texture(R8, size, 1, usage)]
	var fb := rd.framebuffer_create([a[0], n[0]])
	var vf: Array[RDVertexAttribute] = []
	for i in 4:
		var v := RDVertexAttribute.new()
		v.location = i
		v.format = [RenderingDevice.DATA_FORMAT_R32G32B32_SFLOAT, RenderingDevice.DATA_FORMAT_R32G32B32_SFLOAT, RenderingDevice.DATA_FORMAT_R32G32_SFLOAT, RenderingDevice.DATA_FORMAT_R32_SFLOAT][i]
		v.stride = [12, 12, 8, 4][i]
		vf.append(v)
	var format := rd.vertex_format_create(vf)
	var blend := RDPipelineColorBlendState.new()
	blend.attachments = [RDPipelineColorBlendStateAttachment.new(), RDPipelineColorBlendStateAttachment.new()]
	var pipe := rd.render_pipeline_create(_raster, rd.framebuffer_get_format(fb), format, RenderingDevice.RENDER_PRIMITIVE_TRIANGLES,
		RDPipelineRasterizationState.new(), RDPipelineMultisampleState.new(), RDPipelineDepthStencilState.new(), blend)
	var temp: Array[RID] = []
	var draws := []
	for piece in l.pieces:
		var count: int = (piece.at as PackedVector3Array).size()
		var buffers: Array[RID] = []
		for k: String in ["at", "normal", "uv2", "open"]:
			var bytes: PackedByteArray = piece[k].to_byte_array()
			buffers.append(rd.vertex_buffer_create(bytes.size(), bytes))
		draws.append([rd.vertex_array_create(count, format, buffers), piece])
		temp.append_array(buffers)
	var dl := rd.draw_list_begin(fb, RenderingDevice.DRAW_CLEAR_COLOR_ALL, PackedColorArray([Color(0, 0, 0, 0), Color(0, 0, 0, 1)]))
	rd.draw_list_bind_render_pipeline(dl, pipe)
	for d: Array in draws:
		var t: Transform3D = d[1].rest
		var push := PackedFloat32Array([
			t.basis.x.x, t.basis.x.y, t.basis.x.z, 0, t.basis.y.x, t.basis.y.y, t.basis.y.z, 0, t.basis.z.x, t.basis.z.y, t.basis.z.z, 0, t.origin.x, t.origin.y, t.origin.z, 1,
			l.box.position.x, l.box.position.y, l.box.position.z, float(d[1].part), l.box.size.x, l.box.size.y, l.box.size.z, area_scale()]).to_byte_array()
		rd.draw_list_bind_vertex_array(dl, d[0])
		rd.draw_list_set_push_constant(dl, push, push.size())
		rd.draw_list_draw(dl, false, 1)
	rd.draw_list_end()
	var im := RenderingDevice.UNIFORM_TYPE_IMAGE
	var way := []
	for i in 2:
		way.append(rd.uniform_set_create([_uniform(im, 0, [a[i]]), _uniform(im, 1, [n[i]]), _uniform(im, 2, [a[1 - i]]), _uniform(im, 3, [n[1 - i]])], _shader.pad, 0))
	for i in 4:                                # an even count: the result ends up in the first pair
		_run("pad", size / 8, size / 8, way[i % 2])
	p.at = a[0]
	p.normal = n[0]
	var zero := PackedByteArray()
	zero.resize(tiles() * 16)
	p.balls = rd.storage_buffer_create(zero.size(), zero)
	p.held = [p.at, p.normal, p.balls]
	place = p
	_bind()
	_put_box()
	_flush_params()
	_run("tiles", ceili(tiles() / 64.0))
	for r in temp:
		rd.free_rid(r)
	rd.free_rid(pipe)
	rd.free_rid(a[1])
	rd.free_rid(n[1])
	kept[size] = weakref(p)
	l.set_meta(&"gpu", kept)
	return p

## The area at_map.w = 1 stands for. An ordinary texel is about an eighth of it.
func area_scale() -> float:
	return maxf(layout.area, 0.01) * 16.0 / (size * size)

# ---------------------------------------------------------------- running passes
func _put(slot: int, x: float, y := 0.0, z := 0.0, w := 0.0) -> void:
	for i in 4:
		params.encode_float(slot * 16 + i * 4, [x, y, z, w][i])

func _put_ints(seed_value: int, part: int, stage: int) -> void:
	params.encode_u32(160, seed_value & 0xffffffff)
	params.encode_s32(164, part)
	params.encode_s32(168, stage)
	params.encode_s32(172, tiles())

func _put_box() -> void:
	var b := layout.box
	_put(0, b.position.x, b.position.y, b.position.z, area_scale())
	_put(1, b.size.x, b.size.y, b.size.z, size)
	_put_ints(0, -1, 0)

## What a car is, in the order surface.glsl wants it. `c` comes from BodySurface.look_of().
func describe(c: Dictionary) -> void:
	_put_box()
	_put(2, c.rust, c.cover, c.dirt, c.age)
	_put(3, c.front_axle, c.rear_axle, c.wheel, c.arch)
	_put(4, c.sill, c.nose, c.tail, c.height)
	_put(5, c.width, 1.0 if layout.masks else 0.0, 0.0, 0.0)
	_put(6, c.paint.r, c.paint.g, c.paint.b, c.gloss)
	_put(7, c.color.r, c.color.g, c.color.b, 0.0)
	_put(8, c.odd.r, c.odd.g, c.odd.b, 0.0)
	_put(9, c.share[0], c.share[1], c.share[2], c.share[3])

func _flush_params() -> void:
	rd.buffer_update(_params, 0, params.size(), params)

func _run(p: String, x: int, y := 1, set_ := RID(), push := PackedByteArray(), more := RID()) -> void:
	var cl := rd.compute_list_begin()
	rd.compute_list_bind_compute_pipeline(cl, _pipe[p])
	rd.compute_list_bind_uniform_set(cl, set_ if set_.is_valid() else _sets[p], 0)
	if more.is_valid():
		rd.compute_list_bind_uniform_set(cl, more, 1)
	if not push.is_empty():
		rd.compute_list_set_push_constant(cl, push, push.size())
	rd.compute_list_dispatch(cl, x, y, 1)
	rd.compute_list_end()

func _stage(p: String, seed_value: int, part: int, stage: int, x: int, y := 1) -> void:
	_put_ints(seed_value, part, stage)
	_flush_params()
	_run(p, x, y)

func _shrink(only_list: bool) -> void:
	var cl := rd.compute_list_begin()
	rd.compute_list_bind_compute_pipeline(cl, _pipe.mip)
	for i in range(1, levels):
		var s := size >> i
		var side := TILE >> i if only_list and i <= 2 else 0
		var push := PackedInt32Array([s, s, side, size / TILE]).to_byte_array()
		rd.compute_list_bind_uniform_set(cl, _mip_sets[i - 1], 0)
		rd.compute_list_set_push_constant(cl, push, push.size())
		if side > 0:
			rd.compute_list_dispatch_indirect(cl, _list, 32 if i == 1 else 16)
		else:
			rd.compute_list_dispatch(cl, ceili(s / 8.0), ceili(s / 8.0), 1)
		rd.compute_list_add_barrier(cl)
	rd.compute_list_end()

func _all_dirty() -> void:
	var one := PackedInt32Array()
	one.resize(4096)
	one.fill(1)
	rd.buffer_update(_part, 0, 16384, one.to_byte_array())

# ---------------------------------------------------------------- what BodySurface calls
func generate(c: Dictionary) -> void:
	describe(c)
	var g := size / 8
	_stage("score", c.seed, c.odd_part, 0, g, g)
	_stage("cut", c.seed, c.odd_part, 0, 1)
	_stage("score", c.seed, c.odd_part, 1, g, g)
	_stage("cut", c.seed, c.odd_part, 1, 1)
	_stage("generate", c.seed, c.odd_part, 0, g, g)
	_shrink(false)
	_all_dirty()

## `b`: {tool, from, to: points on the car at rest, normal, radius, power, color, gloss, parts: PackedInt32Array of 3, dried}
func brush(b: Dictionary) -> void:
	strokes += 1
	rd.buffer_update(_list, 0, 64, PackedInt32Array([0, 1, 1, 0, 0, 1, 1, 0, 0, 1, 1, 0, 0, 0, 0, 0]).to_byte_array())
	var col: Color = b.color
	var push := PackedFloat32Array([b.from.x, b.from.y, b.from.z, b.radius, b.to.x, b.to.y, b.to.z, b.power, b.normal.x, b.normal.y, b.normal.z, b.tool, col.r, col.g, col.b, b.gloss]).to_byte_array()
	push.append_array((b.parts as PackedInt32Array).to_byte_array())
	push.append_array(PackedInt32Array([strokes]).to_byte_array())
	push.append_array(PackedFloat32Array([b.dried, 0, 0, 0]).to_byte_array())
	var cl := rd.compute_list_begin()
	rd.compute_list_bind_compute_pipeline(cl, _pipe.cull)
	rd.compute_list_bind_uniform_set(cl, _sets.cull, 0)
	rd.compute_list_set_push_constant(cl, push, push.size())
	rd.compute_list_dispatch(cl, ceili(tiles() / 64.0), 1, 1)
	rd.compute_list_add_barrier(cl)
	rd.compute_list_bind_compute_pipeline(cl, _pipe.brush)
	rd.compute_list_bind_uniform_set(cl, _sets.brush, 0)
	rd.compute_list_set_push_constant(cl, push, push.size())
	rd.compute_list_dispatch_indirect(cl, _list, 0)
	rd.compute_list_end()
	_shrink(true)

## What the strokes since the last call did, in hundredths of a square millimeter: [changed, rust, all, bare, paint, dirt, filler, primer].
func take_strokes() -> PackedInt64Array:
	return _strokes_from(rd.buffer_get_data(_work, 64, 64), true)

## The same without waiting: `done` gets it a few frames from now.
func take_strokes_later(done: Callable) -> void:
	if _reading:
		return
	_reading = true
	rd.buffer_get_data_async(_work, func(b: PackedByteArray) -> void:
		_reading = false
		done.call_deferred(_strokes_from(b, false)), 64, 64) # deferred: whoever hears this may want to read again, and doing that in here crashes the engine
	rd.buffer_clear(_work, 64, 64)

func _strokes_from(b: PackedByteArray, clear: bool) -> PackedInt64Array:
	var out := PackedInt64Array()
	for i in 8:
		out.append(b.decode_u32(i * 4))
	if clear:
		rd.buffer_clear(_work, 64, 64)
	return out

func _measure_passes(odd_part: int) -> void:
	_stage("measure", 0, odd_part, 0, ceili(tiles() / 64.0))
	_run("sum", 1)

func measure(odd_part: int) -> PackedFloat32Array:
	_measure_passes(odd_part)
	return rd.buffer_get_data(_total).to_float32_array()

func measure_later(odd_part: int, done: Callable) -> void:
	_measure_passes(odd_part)
	rd.buffer_get_data_async(_total, func(b: PackedByteArray) -> void: done.call_deferred(b.to_float32_array()))

func night(seed_value: int) -> void:
	_stage("whole", seed_value, -1, 0, size / 8, size / 8)
	_shrink(false)
	_all_dirty()

func dry(amount: float) -> void:
	params.encode_float(5 * 16 + 8, amount)
	_stage("whole", 0, -1, 1, size / 8, size / 8)
	_shrink(false)

func finish(tool_: int, share: float, everything: bool, odd_part: int) -> void:
	params.encode_float(5 * 16 + 8, share)
	params.encode_float(5 * 16 + 12, 1.0 if everything else 0.0)
	_stage("score", odd_part, tool_, 2, size / 8, size / 8)
	_stage("cut", odd_part, tool_, 2, 1)
	_stage("whole", odd_part, tool_, 2, size / 8, size / 8)
	_shrink(false)
	_all_dirty()

func set_paint(c: Color, gloss: float) -> void:
	_put(6, c.r, c.g, c.b, gloss)
	_all_dirty()

## The three maps at full size, RGBA8. Waits for the graphics card.
func read() -> Array[PackedByteArray]:
	var out: Array[PackedByteArray] = []
	for t in tex:
		out.append(rd.texture_get_data(t, 0).slice(0, size * size * 4))
	return out

## The same a few frames from now.
func read_later(done: Callable) -> void:
	var got := {}
	for i in 3:
		rd.texture_get_data_async(tex[i], 0, func(b: PackedByteArray) -> void:
			got[i] = b
			if got.size() == 3:
				done.call_deferred([got[0], got[1], got[2]]))

## Every channel after the other, 0 where the car still is as it was found. BodySurface squeezes and stores it.
func pack(c: Dictionary) -> PackedByteArray:
	var found := BodyGpu.new(layout, size)
	found.generate(c)
	var bytes := size * size * 12
	var out := rd.storage_buffer_create(bytes)
	var im := RenderingDevice.UNIFORM_TYPE_IMAGE
	var set_ := rd.uniform_set_create([_uniform(RenderingDevice.UNIFORM_TYPE_STORAGE_BUFFER, 0, [out]), _uniform(im, 1, [found._views[0][0], found._views[1][0], found._views[2][0]])], _shader.pack, 1)
	_run("pack", size / 32, size / 8, RID(), PackedByteArray(), set_)
	var data := rd.buffer_get_data(out)
	rd.free_rid(out)
	return data

func unpack(data: PackedByteArray, across: int) -> void:
	var b := rd.storage_buffer_create(data.size(), data)
	var set_ := rd.uniform_set_create([_uniform(RenderingDevice.UNIFORM_TYPE_STORAGE_BUFFER, 0, [b])], _shader.unpack, 1)
	_put_ints(0, -1, across)
	_flush_params()
	_run("unpack", size / 8, size / 8, RID(), PackedByteArray(), set_)
	rd.free_rid(b)
	_shrink(false)
	_all_dirty()

# ---------------------------------------------------------------- one texel
var _tiny: Array[RID] = []

func probe(uv2: Vector2, done := Callable()) -> Dictionary:
	if _tiny.is_empty():
		for i in 3:
			_tiny.append(_texture(R8, 1, 1, RenderingDevice.TEXTURE_USAGE_CAN_COPY_FROM_BIT | RenderingDevice.TEXTURE_USAGE_CAN_COPY_TO_BIT))
		_held.append_array(_tiny)
	var at := Vector3(clampi(int(uv2.x * size), 0, size - 1), clampi(int(uv2.y * size), 0, size - 1), 0)
	for i in 3:
		rd.texture_copy(tex[i], _tiny[i], at, Vector3.ZERO, Vector3.ONE, 0, 0, 0, 0)
	if not done.is_valid():
		return BodySurface.describe_texel(rd.texture_get_data(_tiny[0], 0), rd.texture_get_data(_tiny[1], 0), rd.texture_get_data(_tiny[2], 0))
	var got := {}
	for i in 3:
		rd.texture_get_data_async(_tiny[i], 0, func(b: PackedByteArray) -> void:
			got[i] = b
			if got.size() == 3:
				done.call_deferred(BodySurface.describe_texel(got[0], got[1], got[2])))
	return {}
