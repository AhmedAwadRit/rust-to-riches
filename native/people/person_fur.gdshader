shader_type spatial;
render_mode cull_disabled, alpha_to_coverage;
// Beards and cropped hair: several thin layers over the skin. UV2.x: how far out this layer is. region: how thick the hair grows here.
uniform sampler2D map : filter_linear_mipmap, repeat_enable;
uniform sampler2D region : filter_linear_mipmap;
uniform vec3 color : source_color = vec3(0.12, 0.08, 0.05);
uniform float grey : hint_range(0.0, 1.0) = 0.0;
uniform vec2 scale = vec2(8.0, 9.0);

void fragment() {
	vec4 t = texture(map, UV * scale);
	float grown = texture(region, UV).r;
	// Far away single hairs are smaller than a pixel: the layers close to the skin then simply cover it.
#if CURRENT_RENDERER == RENDERER_COMPATIBILITY // OpenGL has no textureQueryLod
	vec2 tx = dFdx(UV) * scale * vec2(textureSize(map, 0)), ty = dFdy(UV) * scale * vec2(textureSize(map, 0));
	float lod = clamp((0.5 * log2(max(max(dot(tx, tx), dot(ty, ty)), 1e-12)) - 1.6) / 3.0, 0.0, 1.0);
#else
	float lod = clamp((textureQueryLod(map, UV * scale).y - 1.6) / 3.0, 0.0, 1.0);
#endif
	vec3 col = mix(color, vec3(0.60, 0.585, 0.56), grey * smoothstep(0.25, 0.75, mix(t.b, 0.5, lod)));
	ALBEDO = col * (0.68 + 0.44 * UV2.x) * (0.62 + 0.76 * mix(t.r, 0.5, lod * 0.7));
	float need = 0.06 + UV2.x * 0.62 + (1.0 - smoothstep(0.0, 0.75, grown)) * 0.95;
	// Where it grows thick the layer on the skin has no holes, or skin would glitter through dark hair.
	need -= (1.0 - smoothstep(0.0, 0.3, UV2.x)) * smoothstep(0.55, 0.85, grown) * 0.3;
	// Seen edge-on the outer layers would draw thin rings around the head.
	need += pow(1.0 - abs(dot(NORMAL, VIEW)), 3.0) * 0.55 * UV2.x;
	ALPHA = smoothstep(need - 0.12, need + 0.12, mix(t.a, 0.42, lod * 0.6));
	ALPHA_SCISSOR_THRESHOLD = 0.5;
	ALPHA_ANTIALIASING_EDGE = 0.25;
	ALPHA_TEXTURE_COORDINATE = UV * scale * 256.0;
	ROUGHNESS = 0.82;
	SPECULAR = 0.14;
	AO = 0.72 + 0.28 * UV2.x;
	AO_LIGHT_AFFECT = 0.3;
}
