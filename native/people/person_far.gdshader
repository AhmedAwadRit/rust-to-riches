shader_type spatial;
render_mode cull_disabled;
// A whole person in one picture, for people farther away than a few steps. Alpha: how rough.
// The simplest body has its colors in the points instead and shows only the white corner of the picture.
uniform sampler2D map : source_color, filter_linear_mipmap;

void fragment() {
	vec4 t = texture(map, UV);
	// At the rim of a small triangle the color runs a little past the corners', below zero. pow() of that is not a number, and the glow
	// makes one such pixel a white ball of light.
	vec3 dye = max(COLOR.rgb, vec3(0.0));
	float rough = clamp(t.a * COLOR.a, 0.0, 1.0);
	float wool = 0.45 * smoothstep(0.955, 0.965, rough) * pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 3.0);   // lighter at its edges, as in person_cloth
	ALBEDO = t.rgb * pow(dye, vec3(2.2)) * (FRONT_FACING ? 1.0 : 0.6) * (1.0 + wool);
	ROUGHNESS = rough;
	SPECULAR = 0.35;
}
