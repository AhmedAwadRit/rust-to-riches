shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, cull_back, shadows_disabled, fog_disabled;
// "Click this." It covers the part instead of adding light to it, so that it is as blue on bright metal as on black rubber.

uniform vec3 tint : source_color = vec3(0.31, 0.64, 0.95);
uniform float fill = 0.34;
uniform float pulse = 0.5;

void fragment() {
	float rim = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 1.6);
	float beat = 1.0 - pulse * (0.5 - 0.5 * sin(TIME * 4.0));
	ALBEDO = tint * (1.0 + 0.25 * beat);
	ALPHA = clamp((fill + rim * 0.5) * beat + rim * 0.15, 0.0, 0.85);
}
