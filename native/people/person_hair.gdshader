shader_type spatial;
render_mode cull_disabled, alpha_to_coverage;
// Hair in any color. map: R strands (0.5 = as dyed), G slow light and dark, A shape.
uniform sampler2D map : filter_linear_mipmap_anisotropic;
uniform vec3 color : source_color = vec3(0.12, 0.08, 0.05);
uniform float grey : hint_range(0.0, 1.0) = 0.0;
uniform float cut = 0.42;

void fragment() {
	vec4 t = texture(map, UV);
	float strand = t.r;
	vec3 c = color * mix(0.45, 1.0, clamp(strand * 1.4, 0.0, 1.0)) * (0.7 + 0.6 * t.g);
	c += color * smoothstep(0.55, 0.95, strand) * 0.9;
	c = mix(c, vec3(0.50, 0.49, 0.47) * (0.5 + strand), grey * mix(0.5, smoothstep(0.2, 0.8, fract(strand * 7.3 + t.g * 3.1)), 0.4));   // single white hairs, but no noise
	ALBEDO = c;
	ALPHA = clamp(t.a, 0.0, 1.0);
	ALPHA_SCISSOR_THRESHOLD = cut;
	ALPHA_ANTIALIASING_EDGE = 0.3;
	ALPHA_TEXTURE_COORDINATE = UV * 1024.0;
	ROUGHNESS = 0.52;
	SPECULAR = 0.35;
	ANISOTROPY = 0.5;
	if (!FRONT_FACING) {   // the inside lies in the hair's own shade; the engine turns the normal by itself
		ALBEDO *= 0.6;
		SPECULAR = 0.05;
		ROUGHNESS = 1.0;
	}
	AO = 0.6 + 0.4 * strand;
}
