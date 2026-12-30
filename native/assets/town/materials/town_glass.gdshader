// Window panes: clear in the middle, salt and dust toward the frame. The room behind is real, only shallow.
shader_type spatial;
render_mode blend_mix, depth_draw_opaque, cull_back, shadows_disabled;
uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable;
uniform float night : hint_range(0.0, 1.0) = 0.0;
varying vec3 v_world; varying vec3 v_n;
void vertex() { v_world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; v_n = normalize(mat3(MODEL_MATRIX) * NORMAL); }
void fragment() {
	vec2 p = vec2(v_world.x * abs(v_n.z) + v_world.z * abs(v_n.x), v_world.y); vec4 g = texture(noise_tex, p * 0.4); float f = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 4.0);
	float dirt = clamp(COLOR.a * 0.0 + smoothstep(0.45, 0.95, g.r) * 0.20 + 0.10 * texture(noise_tex, vec2(p.x * 1.2, p.y * 0.1)).b + 0.10 * max(v_n.z, 0.0), 0.0, 0.5);
	ALBEDO = mix(vec3(0.012, 0.018, 0.017), vec3(0.30, 0.31, 0.29), dirt); ROUGHNESS = 0.045 + dirt * 0.5; METALLIC = 0.0; SPECULAR = 0.75;
	NORMAL = normalize(NORMAL + (VIEW_MATRIX * vec4((g.g - 0.5) * 0.012, (g.a - 0.5) * 0.004, (g.r - 0.5) * 0.012, 0.0)).xyz);
	ALPHA = clamp(mix(0.30, 0.95, f) + dirt * 0.7, 0.0, 0.97);
}
