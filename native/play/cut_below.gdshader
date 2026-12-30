shader_type spatial;
// Only the grip of the hand lamp: its own cord hangs down in a loop, and under a hood another one leads over the fender.
render_mode cull_disabled;
uniform float cut = -0.335;
uniform vec3 color : source_color = vec3(0.022, 0.023, 0.025);
varying vec3 at;
void vertex() { at = VERTEX; }
void fragment() {
	if (at.y < cut || length(at.xz) > 0.028) discard;
	ALBEDO = color;
	ROUGHNESS = 0.62;
	SPECULAR = 0.4;
}
