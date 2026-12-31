@tool
class_name Slim
## Direct3D 12 gives every buffer at least 64 KB. A bolt of 2 KB used to have eleven of them: its shape, one more for every level of detail, and all of that
## again as a simpler copy for shadows. One car with its engine took 500 MB of the graphics card that way, for 20 MB of shapes, and a card of 4 GB was full.
## Small shapes are drawn in full anyway wherever they are drawn at all, so they do without. The import scripts of all models call this.

const FEW := 2000 ## triangles up to which a shape needs neither

## Takes both from the small surfaces of every mesh in this scene. In a town, where things are seen from far away, `few` can be less.
static func scene(root: Node, few := FEW) -> void:
	var done := {}
	for n: Node in [root] + root.find_children("*", "MeshInstance3D", true, false):
		if n is MeshInstance3D and n.mesh is ArrayMesh and not done.has(n.mesh):
			done[n.mesh] = true
			mesh(n.mesh, few)

static func mesh(m: ArrayMesh, few := FEW) -> void:
	if m.get_blend_shape_count() > 0:
		return
	var list: Array = m.get("_surfaces")
	var changed := false
	var most := 0
	for s: Dictionary in list:
		var triangles: int = s.get("index_count", s.get("vertex_count", 0)) / 3
		most = maxi(most, triangles)
		if triangles <= few and s.get("lods", []):
			s.erase("lods")
			changed = true
	if most <= few and m.shadow_mesh:
		m.shadow_mesh = null
	if changed:
		m.set("_surfaces", list)
