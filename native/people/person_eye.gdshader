shader_type spatial;
uniform sampler2D map : source_color, filter_linear_mipmap_anisotropic;

void fragment() {
	vec3 c = texture(map, UV).rgb;
	ALBEDO = c * 0.86;
	ROUGHNESS = 0.06;
	SPECULAR = 0.65;
	// Lids shade the top of the eyeball.
	AO = clamp(0.62 + 0.5 * dot(NORMAL, (VIEW_MATRIX * vec4(0.0, -1.0, 0.0, 0.0)).xyz) + 0.25, 0.35, 1.0);
	AO_LIGHT_AFFECT = 0.45;
}
