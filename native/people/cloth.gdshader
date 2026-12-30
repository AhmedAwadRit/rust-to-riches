shader_type spatial;
render_mode cull_disabled;
// Woven cloth of one color. map_m: R shade, G worn pale, B grime, A lining and stitches. weave: R G normal, B height, A thread variation.
uniform vec3 color : source_color = vec3(0.17, 0.23, 0.31);
uniform vec3 color_lining : source_color = vec3(0.34, 0.38, 0.42);
uniform sampler2D map_n : hint_normal, filter_linear_mipmap_anisotropic;
uniform sampler2D map_m : hint_default_white, filter_linear_mipmap_anisotropic;
uniform sampler2D weave : filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec2 weave_scale = vec2(23.0, 28.0);
uniform float weave_depth = 0.8;
uniform float dirt : hint_range(0.0, 1.0) = 0.5;
uniform float relief : hint_range(0.0, 3.0) = 1.0;

void fragment() {
	vec4 m = texture(map_m, UV);
	vec4 w = texture(weave, UV * weave_scale);
	vec3 c = mix(color, color_lining, m.a * 0.8);
	c *= 0.62 + 0.76 * m.r;
	c *= 0.80 + 0.40 * w.a;
	c = mix(c, c * 1.55 + 0.03, m.g * 0.55);
	c = mix(c, vec3(0.022, 0.019, 0.016), m.b * dirt * 0.72);
	ALBEDO = c;
	ROUGHNESS = 0.93 - m.b * dirt * 0.22;
	SPECULAR = 0.25;
	vec3 n = texture(map_n, UV).rgb;
	n.xy = mix(n.xy, n.xy + (w.rg - 0.5) * weave_depth, 1.0);
	NORMAL_MAP = n;
	NORMAL_MAP_DEPTH = relief;
	AO = 0.7 + 0.3 * w.b;
}
