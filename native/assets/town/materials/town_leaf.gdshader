// Leaves on cards. Rain makes them darker, not shiny: a card is flat and would throw back the whole sky like a tin plate.
// COLOR.rgb tint, COLOR.a how far the wind moves it; UV2 = (phase, shade inside the crown).
shader_type spatial;
render_mode cull_disabled, depth_draw_opaque, diffuse_burley;
uniform sampler2D sheet : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D normals : hint_normal, filter_linear_mipmap_anisotropic, repeat_disable;
uniform float wind : hint_range(0.0, 3.0) = 1.0;
uniform float wet : hint_range(0.0, 1.0) = 0.0;
uniform float night : hint_range(0.0, 1.0) = 0.0;
varying float v_shade; varying vec3 v_w;
void vertex() {
	vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; float t = TIME; float gust = 0.55 + 0.45 * sin(t * 0.7 + w.x * 0.06 - w.z * 0.05) * sin(t * 0.31 + w.z * 0.03); float ph = UV2.x * 6.28 + w.x * 0.7 + w.z * 0.5;
	vec3 push = vec3(0.75, 0.0, -0.62) * (0.35 + 0.65 * sin(t * 1.7 + ph)) + vec3(0.25, 0.18, 0.25) * sin(t * vec3(5.1, 6.3, 4.6) + ph * 2.7) * 0.35;
	w += push * COLOR.a * gust * wind; VERTEX = (inverse(MODEL_MATRIX) * vec4(w, 1.0)).xyz; v_shade = UV2.y; v_w = w;
}
void fragment() {
	vec4 a = texture(sheet, UV); float px = length(fwidth(UV)) * 2048.0; vec3 n = NORMAL; if (!FRONT_FACING) n = -n;
	ALBEDO = a.rgb * pow(max(COLOR.rgb, vec3(0.0)), vec3(2.2)) * mix(0.62, 1.05, v_shade) * mix(1.0, 0.80, wet); ALPHA = clamp(a.a * (1.0 + 0.18 * log2(max(px, 1.0))), 0.0, 1.0); ALPHA_SCISSOR_THRESHOLD = 0.42; ALPHA_ANTIALIASING_EDGE = 0.3; ALPHA_TEXTURE_COORDINATE = UV * vec2(textureSize(sheet, 0));
	NORMAL = n; NORMAL_MAP = texture(normals, UV).rgb; NORMAL_MAP_DEPTH = 0.7; ROUGHNESS = mix(0.78, 0.58, wet); SPECULAR = mix(0.12, 0.15, wet); AO = mix(0.6, 1.0, v_shade); AO_LIGHT_AFFECT = 0.5; EMISSION = ALBEDO * vec3(0.095, 0.112, 0.150) * night; BACKLIGHT = ALBEDO * vec3(0.70, 0.80, 0.35) * 0.65;
}
