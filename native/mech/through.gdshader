shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, depth_test_inverted, cull_back, shadows_disabled, fog_disabled;
// What glows, where something stands in front of it: a faint shape of it through the metal, so that nobody has to search.

uniform vec3 tint : source_color = vec3(0.31, 0.64, 0.95);
uniform float pulse = 0.5;

void fragment() {
	float rim = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 1.6);
	float beat = 1.0 - pulse * (0.5 - 0.5 * sin(TIME * 4.0));
	ALBEDO = tint * 1.1;
	ALPHA = clamp((0.16 + rim * 0.3) * beat, 0.0, 0.5);
}
