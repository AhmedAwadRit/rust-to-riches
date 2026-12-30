shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, cull_back, shadows_disabled, fog_disabled;
// Where the part in your hand belongs.

uniform vec3 tint : source_color = vec3(0.91, 0.47, 0.2);
uniform float strength = 1.0;

void fragment() {
	float rim = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 1.8);
	float line = smoothstep(0.42, 0.5, abs(fract(FRAGCOORD.y * 0.125 + TIME * 0.6) - 0.5));
	ALBEDO = tint;
	ALPHA = clamp((0.10 + rim * 0.55 + line * 0.05) * strength, 0.0, 0.85);
}
