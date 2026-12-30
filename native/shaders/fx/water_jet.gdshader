// The fan of a pressure washer: a flat sheet that tears into threads. One quad pair, one unit long, stretched to the panel.
shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_disabled, unshaded, shadows_disabled;
uniform sampler2D noise : repeat_enable, filter_linear_mipmap;
uniform vec3 color : source_color = vec3(0.86, 0.90, 0.93);
void fragment() {
	float along = 1.0 - UV.y, x = (UV.x - 0.5) / mix(0.08, 1.0, along);
	float n = texture(noise, vec2(x * 0.45, along * 0.25 - TIME * 5.0)).r * 0.6 + texture(noise, vec2(x * 1.3 + 0.3, along * 0.5 - TIME * 8.0)).r * 0.4;
	float side = smoothstep(0.5, 0.38, abs(x));
	ALBEDO = color * mix(0.8, 1.0, n);
	ALPHA = side * smoothstep(0.25 + 0.3 * along, 0.85, n + 0.25 * (1.0 - along)) * mix(0.75, 0.28, along) * smoothstep(0.0, 0.03, along);
}
