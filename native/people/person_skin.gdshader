shader_type spatial;
// Faces and hands of other people. The picture carries the color; the shader adds pores, shine and a tint so few pictures make many people.
uniform sampler2D map : source_color, filter_linear_mipmap_anisotropic, repeat_disable;   // some arm faces reach past the edge
uniform sampler2D pores : filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec3 tint : source_color = vec3(1.0);
uniform float redness : hint_range(-1.0, 1.0) = 0.0;
uniform float warmth = 1.22;
uniform vec2 pore_scale = vec2(26.0, 30.0);
uniform float pore_depth = 0.35;
uniform float shine : hint_range(0.0, 1.0) = 0.45;

void fragment() {
	vec3 c = texture(map, UV).rgb;
	vec4 p = texture(pores, UV * pore_scale);
	c *= tint;
	// The pictures were lit flat and white; skin outdoors is warmer than that.
	c = max(mix(vec3(dot(c, vec3(0.3, 0.59, 0.11))), c, warmth), vec3(0.0));
	c *= mix(vec3(1.0), vec3(1.10, 0.92, 0.90), redness);
	c *= 0.94 + 0.12 * p.b;
	ALBEDO = c;
	ROUGHNESS = clamp(0.66 - shine * 0.30 + (0.5 - p.b) * 0.22, 0.2, 1.0);
	SPECULAR = 0.42;
	NORMAL_MAP = vec3(mix(vec2(0.5), p.rg, pore_depth), 1.0);
	// No light under the skin: the engine smears it over every edge between skin and hair as a pale line, and it costs a set of screen pictures.
}
