shader_type spatial;
render_mode cull_disabled;
// Only for shadows: the simple body, a little thinner than the real one, so it does not darken the skin it lies in.
uniform float thinner = 0.006;
instance uniform float head = 0.0;   // the head lies in this corner of the picture. Its few faces would draw corners on the cheeks, so it is thinner still.

void vertex() {
	VERTEX -= NORMAL * (UV.x < head && UV.y < head ? 0.016 : thinner);
}

void fragment() {
	ALBEDO = vec3(0.5);
}
