// The slab. UV in meters, UV2 covers the whole floor once. mask_a: oil, traffic, cracks, patch. mask_b: yellow paint, white paint, damp, dust.
// The masks are soft and low resolution on purpose: the concrete's own height decides where exactly paint and oil end.
shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx, cull_back;
uniform sampler2D albedo_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D normal_tex : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D orm_tex : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D patch_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D grunge_tex : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D mask_a : filter_linear_mipmap_anisotropic, repeat_disable, hint_default_black;
uniform sampler2D mask_b : filter_linear_mipmap_anisotropic, repeat_disable, hint_default_black;
uniform float size_m = 1.9;
uniform vec3 albedo : source_color = vec3(1.0);
uniform vec3 paint_a : source_color = vec3(0.72, 0.52, 0.12);
uniform vec3 paint_b : source_color = vec3(0.70, 0.69, 0.64);
uniform float wetness : hint_range(0.0, 1.0) = 0.0;
void fragment() {
	vec2 uv = UV / size_m; vec2 ur = vec2(-uv.y, uv.x) * 0.53 + 0.37;
	vec4 g = texture(grunge_tex, UV * 0.17); vec4 g2 = texture(grunge_tex, UV * 0.9 + 0.2);
	vec4 a = texture(mask_a, UV2); vec4 b = texture(mask_b, UV2);
	vec3 c1 = texture(albedo_tex, uv).rgb; vec3 c2 = texture(albedo_tex, ur).rgb;
	vec3 orm = texture(orm_tex, uv).rgb;
	float mixer = smoothstep(0.35, 0.65, g.a);
	vec3 col = mix(c1, c2, mixer) * albedo * mix(0.82, 1.12, g.r);
	float h = dot(c1, vec3(0.6)) * 0.8 + g2.r * 0.55;
	float rough = clamp(orm.g * 0.95 + (g2.r - 0.5) * 0.15, 0.25, 1.0);
	float nd = 1.0;
	float patch = smoothstep(0.45, 0.55, a.a + (g2.a - 0.5) * 0.12);
	col = mix(col, texture(patch_tex, UV / 2.6 + 0.4).rgb * vec3(1.10, 1.04, 0.95), patch);
	rough = mix(rough, 0.86, patch * 0.7);
	float ya = smoothstep(h - 0.12, h + 0.12, b.r * 1.15); float wa = smoothstep(h - 0.12, h + 0.12, b.g * 1.15);
	col = mix(col, paint_a * mix(0.75, 1.1, g2.r), ya); col = mix(col, paint_b * mix(0.75, 1.1, g2.r), wa);
	float pt = max(ya, wa); rough = mix(rough, 0.5, pt); nd = mix(nd, 0.6, pt);
	float tr = clamp(a.g * mix(0.55, 1.25, g2.r), 0.0, 1.0);
	col *= mix(vec3(1.0), vec3(0.36, 0.34, 0.33), tr); rough = mix(rough, rough * 0.72, tr * 0.8);
	float du = clamp(b.a * mix(0.3, 1.2, g2.r), 0.0, 1.0);
	col = mix(col, vec3(0.36, 0.33, 0.28), du * 0.75); rough = mix(rough, 0.97, du);
	float cr = smoothstep(0.35, 0.75, a.b); col = mix(col, vec3(0.035, 0.03, 0.026), cr * 0.9); rough = mix(rough, 0.95, cr);
	float dm = clamp(max(b.b, wetness * smoothstep(0.35, 0.7, g.a)), 0.0, 1.0);
	col *= mix(1.0, 0.5, dm); rough = mix(rough, mix(0.42, 0.14, dm), dm); nd = mix(nd, 0.45, dm);
	float oil = smoothstep(h - 0.18, h + 0.22, a.r * 1.5);
	float fresh = smoothstep(0.62, 0.92, a.r);
	col = mix(col, col * vec3(0.22, 0.20, 0.185) + 0.003, oil * 0.92); rough = mix(rough, mix(0.55, 0.13, fresh), oil); nd = mix(nd, mix(0.7, 0.15, fresh), oil);
	ALBEDO = col; ROUGHNESS = rough; METALLIC = 0.0; SPECULAR = 0.5;
	NORMAL_MAP = texture(normal_tex, uv).rgb; NORMAL_MAP_DEPTH = nd;
	AO = mix(orm.r, 1.0, 0.3) * (1.0 - cr * 0.6); AO_LIGHT_AFFECT = 0.2;
}
