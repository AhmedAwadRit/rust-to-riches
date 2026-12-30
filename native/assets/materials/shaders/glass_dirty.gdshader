// Window glass and roof lights that nobody has cleaned. UV2 runs 0..1 over each pane, so dirt sits in the corners.
// `glow` is the daylight that the dirt itself scatters into the room; garage.gd sets it from the time of day.
shader_type spatial;
render_mode blend_mix, depth_draw_opaque, cull_disabled, diffuse_burley, specular_schlick_ggx, shadows_disabled;
uniform sampler2D grunge_tex : filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec3 tint : source_color = vec3(0.62, 0.68, 0.66);
uniform vec3 dirt_color : source_color = vec3(0.42, 0.40, 0.34);
uniform float dirt : hint_range(0.0, 1.0) = 0.4;
uniform float clear_alpha : hint_range(0.0, 1.0) = 0.12;
uniform float rough = 0.08;
instance uniform vec3 glow : source_color = vec3(0.0);
void fragment() {
	vec4 g = texture(grunge_tex, UV * 0.55 + fract(NODE_POSITION_WORLD.xy * 0.29)); vec4 g2 = texture(grunge_tex, UV * 2.1);
	vec2 e = abs(UV2 - 0.5) * 2.0; float corner = pow(max(e.x, e.y), 5.0) * 0.55 + pow(e.x * e.y, 3.0) * 0.6;
	float d = clamp(dirt * (0.35 + g.r * 0.55 + g.g * 0.65) + corner * dirt * 1.4 + (g2.r - 0.5) * 0.18 * dirt, 0.0, 1.0);
	ALBEDO = mix(tint * 0.25, dirt_color, d);
	ALPHA = clamp(mix(clear_alpha, 0.97, d), 0.0, 1.0);
	ROUGHNESS = mix(rough, 0.75, d); METALLIC = 0.0; SPECULAR = 0.5;
	EMISSION = glow * mix(tint, dirt_color * 1.7, d * 0.7) * d;
}
