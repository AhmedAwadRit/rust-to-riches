shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_disabled, shadows_disabled;
// Eyebrows and lashes: soft hairs laid over the skin.
uniform sampler2D map : filter_linear_mipmap_anisotropic;
uniform vec3 color : source_color = vec3(0.1, 0.07, 0.05);
uniform float strength = 0.9;

void fragment() {
	vec4 t = texture(map, UV);
	ALBEDO = color * (0.7 + 0.8 * t.r);
	ALPHA = t.a * strength;
	ROUGHNESS = 0.7;
	SPECULAR = 0.15;
}
