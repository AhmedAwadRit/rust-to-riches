shader_type spatial;
// Work gloves: knitted back, rubber-dipped palm. Uses the hand's own masks for where the palm is.
uniform vec3 color : source_color = vec3(0.42, 0.40, 0.36);
uniform vec3 color_palm : source_color = vec3(0.09, 0.095, 0.10);
uniform sampler2D map_m : filter_linear_mipmap_anisotropic;
uniform sampler2D map_d : filter_linear_mipmap_anisotropic;
uniform sampler2D weave : filter_linear_mipmap_anisotropic, repeat_enable;
uniform float dirt : hint_range(0.0, 1.0) = 0.5;

void fragment() {
	vec4 d = texture(map_d, UV);
	vec4 w = texture(weave, UV * 34.0);
	float edge = texture(map_m, UV).r + (d.a - 0.3) * 0.12;
	float dip = smoothstep(0.40, 0.46, edge);
	vec3 c = mix(color * (0.62 + 0.6 * w.a), color_palm * (0.85 + 0.3 * d.r), dip);
	ALBEDO = mix(c, vec3(0.025, 0.022, 0.018), d.a * dirt * 0.7);
	ROUGHNESS = mix(0.95, 0.55 + d.g * 0.25, dip);
	SPECULAR = 0.3;
	NORMAL_MAP = vec3(mix(w.rg, vec2(0.5) + (w.rg - 0.5) * 0.18, dip), 1.0);
	NORMAL_MAP_DEPTH = 1.1;
}
