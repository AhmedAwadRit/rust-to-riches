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
		for i in st.meshes.size():
			var m: ImporterMesh = st.meshes[i].mesh
			var part: String = st.json.meshes[i].name
			for k in m.get_surface_count():
				var mat := m.get_surface_material(k)
				m.set_surface_name(k, mat.resource_name if mat else "")
				m.set_surface_material(k, null)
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
