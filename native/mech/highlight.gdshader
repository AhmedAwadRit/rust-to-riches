shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_back, shadows_disabled, fog_disabled;
// Laid over a part or a bolt: a rim of light, and a breath of fill so flat faces answer too.

uniform vec3 tint : source_color = vec3(0.91, 0.47, 0.2);
uniform float strength = 0.75;
uniform float fill = 0.045;
uniform float pulse = 0.15;

void fragment() {
	float rim = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 3.0);
	float beat = 1.0 - pulse + pulse * sin(TIME * 5.0);
	ALBEDO = tint * (fill + rim) * strength * beat;
}
