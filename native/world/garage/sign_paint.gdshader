shader_type spatial;
render_mode blend_mix, depth_draw_never, shadows_disabled;
// Lettering painted on the boards over the shutters. See art/garage/paint_sign.py for what the three colors of the picture say.
uniform sampler2D mask : filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D grunge_tex : filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec3 paint : source_color = vec3(0.085, 0.10, 0.12);
uniform vec3 before : source_color = vec3(0.40, 0.16, 0.12);
uniform vec2 size_m = vec2(11.4, 0.76);

void fragment() {
	vec3 m = texture(mask, UV).rgb;
	vec2 at = UV * size_m;
	vec4 g = texture(grunge_tex, at * 0.8);
	vec4 g2 = texture(grunge_tex, at * 0.23 + 0.4);
	// Weather comes from the top and at the joints of the boards; what is gone, is gone in flakes.
	float joint = 1.0 - smoothstep(0.0, 0.05, abs(fract(at.x / (size_m.x / 5.0) + 0.5) - 0.5) * size_m.x / 5.0);
	float gone = smoothstep(0.60, 0.72, g.b * 0.45 + g2.g * 0.35 + (1.0 - UV.y) * 0.16 + joint * 0.3);
	float fresh = m.r * (1.0 - gone * 0.85);
	float old = m.g * 0.20 * (1.0 - gone) * g2.r;
	ALBEDO = mix(before, paint * mix(0.85, 1.5, m.b), step(old, fresh));
	ALPHA = max(fresh * mix(0.88, 1.0, m.b), old);
	ROUGHNESS = mix(0.55, 0.8, g.r);
	SPECULAR = 0.4;
}
