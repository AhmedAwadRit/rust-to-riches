extends SceneTree
## Turns what art/people/person_build.py wrote into the game's own files, with simpler versions for a distance.
##   gd.sh --headless -s res://people/person_pack.gd -- <folder with .glb and .json> [id ...]

func _init() -> void:
	var a := OS.get_cmdline_user_args()
	pack(a[0], a.slice(1))
	quit(0)

static func pack(from: String, ids: Array) -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://assets/people/cast"))
	for f in DirAccess.get_files_at(from):
		var id := f.get_basename()
		if f.get_extension() != "glb" or (not ids.is_empty() and not (id in ids)):
			continue
		var doc := GLTFDocument.new()
		var st := GLTFState.new()
		if doc.append_from_file(from.path_join(f), st) != OK:
			print("cannot read ", f)
			continue
		var info: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(from.path_join(id + ".json")))
		var out := Resource.new()
		var note := ""
		var parts := {}
		for i in st.meshes.size():
			var m: ImporterMesh = st.meshes[i].mesh
			for k in m.get_surface_count():
				var mat := m.get_surface_material(k)
				m.set_surface_name(k, mat.resource_name if mat else "")
				m.set_surface_material(k, null)
			parts[String(st.json.meshes[i].name)] = m
		parts.head = _still(parts.head, parts.body)
		for part: String in parts:
			var m: ImporterMesh = parts[part]
			m.generate_lods(60.0, 25.0, [])
			var tri := 0
			var far := 0
			for k in m.get_surface_count():
				tri += m.get_surface_arrays(k)[Mesh.ARRAY_INDEX].size() / 3
				var n := m.get_surface_lod_count(k)
				far += (m.get_surface_lod_indices(k, n - 1).size() if n else m.get_surface_arrays(k)[Mesh.ARRAY_INDEX].size()) / 3
			note += "%s %d..%d  " % [part, tri, far]
			var mesh := m.get_mesh()
			mesh.resource_name = part
			out.set_meta(part, mesh)
		note += _far(out, from.path_join(id))
		out.set_meta("rest", PackedFloat32Array(info.rest))
		out.set_meta("names", PackedStringArray(info.names))
		out.set_meta("parents", PackedInt32Array(info.parents))
		out.set_meta("look", info.look)
		if info.has("poses"):
			var poses := {}
			for p: String in info.poses:
				poses[p] = PackedFloat32Array(info.poses[p])
			out.set_meta("poses", poses)
		var path := "res://assets/people/cast/%s.res" % id
		var err := ResourceSaver.save(out, path, ResourceSaver.FLAG_COMPRESS)
		print(id, " ", error_string(err), " ", note, FileAccess.get_file_as_bytes(path).size() / 1024, " KB")

## The simple versions that art/people/far.py made: one surface with one picture each.
static func _far(out: Resource, base: String) -> String:
	if not FileAccess.file_exists(base + "_far.json"):
		return "NO FAR VERSION  "
	var where: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(base + "_far.json"))
	var b := FileAccess.get_file_as_bytes(base + "_far.bin")
	var note := ""
	for part: String in where:
		var cut := func(k: String) -> PackedByteArray: return b.slice(int(where[part][k][0]), int(where[part][k][0]) + int(where[part][k][1]))
		var a := []
		a.resize(Mesh.ARRAY_MAX)
		a[Mesh.ARRAY_VERTEX] = (cut.call("pos") as PackedByteArray).to_vector3_array()
		a[Mesh.ARRAY_NORMAL] = (cut.call("nrm") as PackedByteArray).to_vector3_array()
		a[Mesh.ARRAY_TEX_UV] = (cut.call("uv") as PackedByteArray).to_vector2_array()
		if where[part].has("col"):
			var c := (cut.call("col") as PackedByteArray).to_float32_array()
			var dye := PackedColorArray()
			for i in c.size() / 4:
				dye.append(Color(c[i * 4], c[i * 4 + 1], c[i * 4 + 2], c[i * 4 + 3]))   # alpha: how rough
			a[Mesh.ARRAY_COLOR] = dye
		a[Mesh.ARRAY_BONES] = (cut.call("jnt") as PackedByteArray).to_int32_array()
		a[Mesh.ARRAY_WEIGHTS] = (cut.call("wgt") as PackedByteArray).to_float32_array()
		a[Mesh.ARRAY_INDEX] = (cut.call("tri") as PackedByteArray).to_int32_array()
		var m := ArrayMesh.new()
		m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
		m.surface_set_name(0, part)
		m.resource_name = part
		out.set_meta(part, m)
		note += "%s %d  " % [part, a[Mesh.ARRAY_INDEX].size() / 3]
	var i := Image.load_from_file(base + "_far.png")
	i.generate_mipmaps()
	i.compress(Image.COMPRESS_S3TC, Image.COMPRESS_SOURCE_SRGB)
	out.set_meta("far_map", i)
	out.set_meta("head_corner", float(where.mid.head))
	return note

## Neck, skull and arms belong to the head's picture but no mood moves them. Every mood would be stored for them all the same, so they go to the body.
static func _still(head: ImporterMesh, body: ImporterMesh) -> ImporterMesh:
	var new := ImporterMesh.new()
	new.set_blend_shape_mode(head.get_blend_shape_mode())
	for b in head.get_blend_shape_count():
		new.add_blend_shape(head.get_blend_shape_name(b))
	var added := head.get_blend_shape_mode() == Mesh.BLEND_SHAPE_MODE_RELATIVE
	for k in head.get_surface_count():
		var a := head.get_surface_arrays(k)
		var moods: Array[Array] = []
		for b in head.get_blend_shape_count():
			moods.append(head.get_surface_blend_shape_arrays(k, b))
		var name := head.get_surface_name(k)
		if name == "skin_head":
			var at: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
			var moves := PackedByteArray()
			moves.resize(at.size())
			for m in moods:
				var to: PackedVector3Array = m[Mesh.ARRAY_VERTEX]
				for v in at.size():
					if (to[v] if added else to[v] - at[v]).length_squared() > 1e-10:
						moves[v] = 1
			var tri: PackedInt32Array = a[Mesh.ARRAY_INDEX]
			var alive := PackedInt32Array()
			var still := PackedInt32Array()
			for t in range(0, tri.size(), 3):
				var c := tri.slice(t, t + 3)
				if moves[c[0]] or moves[c[1]] or moves[c[2]]:
					alive.append_array(c)
				else:
					still.append_array(c)
			if not still.is_empty():
				body.add_surface(Mesh.PRIMITIVE_TRIANGLES, _pick(a, still), [], {}, null, name)
				for b in moods.size():
					moods[b] = _pick(moods[b], alive, false)
				a = _pick(a, alive)
		new.add_surface(Mesh.PRIMITIVE_TRIANGLES, a, moods, {}, null, name, head.get_surface_format(k) & Mesh.ARRAY_FLAG_USE_8_BONE_WEIGHTS)
	return new

## Only the points these triangles use.
static func _pick(a: Array, tri: PackedInt32Array, with_index := true) -> Array:
	var new_at := {}
	var from := PackedInt32Array()
	var index := PackedInt32Array()
	for v in tri:
		if not new_at.has(v):
			new_at[v] = from.size()
			from.append(v)
		index.append(new_at[v])
	var out := []
	out.resize(Mesh.ARRAY_MAX)
	var many: int = a[Mesh.ARRAY_VERTEX].size()
	for k in Mesh.ARRAY_MAX:
		if k == Mesh.ARRAY_INDEX or a[k] == null:
			continue
		var wide: int = a[k].size() / many
		var x: Variant = a[k].duplicate()
		x.resize(from.size() * wide)
		for i in from.size():
			for w in wide:
				x[i * wide + w] = a[k][from[i] * wide + w]
		out[k] = x
	if with_index:
		out[Mesh.ARRAY_INDEX] = index
	return out
