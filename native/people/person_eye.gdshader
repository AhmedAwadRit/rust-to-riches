shader_type spatial;
uniform sampler2D map : source_color, filter_linear_mipmap_anisotropic;

void fragment() {
	vec3 c = texture(map, UV).rgb;
	// The picture's irises are darker than real ones, which catch light from the side.
	float l = dot(c, vec3(0.3, 0.59, 0.11));
	c *= mix(1.9, 1.0, smoothstep(0.10, 0.45, l)) * smoothstep(-0.02, 0.03, l);
	c = mix(vec3(dot(c, vec3(0.3, 0.59, 0.11))), c, 0.68);
	ALBEDO = c * 0.80;
	float facing = clamp(dot(NORMAL, VIEW), 0.0, 1.0);
	ROUGHNESS = mix(0.45, 0.06, smoothstep(0.45, 0.8, facing));
	SPECULAR = 0.6 * smoothstep(0.3, 0.75, facing);
	// Lids shade the top of the eyeball.
	AO = clamp(0.87 + 0.5 * dot(NORMAL, (VIEW_MATRIX * vec4(0.0, -1.0, 0.0, 0.0)).xyz), 0.35, 1.0);
	AO_LIGHT_AFFECT = 0.35;
}
