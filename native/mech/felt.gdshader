shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, depth_test_disabled, cull_back, shadows_disabled, fog_disabled;
// What your fingers find behind the metal where your eyes do not reach.

uniform vec3 tint : source_color = vec3(0.91, 0.47, 0.2);
uniform float strength = 1.0;
uniform float pulse = 0.25;

void fragment() {
	float rim = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 1.4);
	float beat = 1.0 - pulse + pulse * sin(TIME * 3.0);
	ALBEDO = tint;
	ALPHA = clamp((0.22 + rim * 0.6) * strength * beat, 0.0, 0.85);
}
