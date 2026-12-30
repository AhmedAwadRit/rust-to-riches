shader_type spatial;
// The player's hands. hand_m: R palm, G redness, B creases, A nail. hand_d: R light and dark, G roughness, B veins, A smudges.
#include "res://people/skin.gdshaderinc"
uniform sampler2D map_n : hint_normal, filter_linear_mipmap_anisotropic;
uniform sampler2D map_m : filter_linear_mipmap_anisotropic;
uniform sampler2D map_d : filter_linear_mipmap_anisotropic;
uniform float dirt : hint_range(0.0, 1.0) = 0.45;
uniform float relief : hint_range(0.0, 2.0) = 1.0;

void fragment() {
	vec4 m = texture(map_m, UV);
	vec4 d = texture(map_d, UV);
	vec3 c = mix(tone, tone_palm, m.r);
	c = mix(c, tone_blush, m.g * 0.5);
	c = mix(c, tone_nail, m.a * 0.8);
	c *= 1.0 + (d.r - 0.5) * 2.4;
	c *= 1.0 - d.b * vec3(0.22, 0.13, 0.10);
	float g = clamp(m.b * smoothstep(0.0, 0.5, dirt) * 0.85 + d.a * smoothstep(0.25, 1.0, dirt) * 0.7, 0.0, 0.92);
	ALBEDO = mix(c, GREASE, g);
	ROUGHNESS = clamp(mix(0.34 + d.g * 0.34, 0.42, g), 0.18, 1.0);
	SPECULAR = mix(0.42, 0.5, m.a);
	NORMAL_MAP = texture(map_n, UV).rgb;
	NORMAL_MAP_DEPTH = relief;
	AO = 1.0 - m.b * 0.35;
	SSS_STRENGTH = sss * (1.0 - g);
}
