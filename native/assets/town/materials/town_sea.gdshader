// The sea: long swell far out, chop near, green over stone, foam where it meets things.
shader_type spatial;
render_mode blend_mix, depth_draw_always, cull_back, specular_schlick_ggx;
uniform sampler2D wave_tex : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable;
uniform sampler2D depth_tex : hint_depth_texture, filter_nearest;
uniform vec3 deep : source_color = vec3(0.045, 0.115, 0.135);
uniform vec3 shallow : source_color = vec3(0.16, 0.27, 0.25);
uniform float day = 1.0;
varying vec3 v_world; varying float v_calm;
float swell(vec2 p, float t) { return 0.10 * sin(p.x * 0.11 + p.y * 0.29 + t * 0.9) + 0.06 * sin(-p.x * 0.23 + p.y * 0.41 + t * 1.25) + 0.035 * sin(p.x * 0.7 + p.y * 0.55 - t * 1.7); }
void vertex() {
	v_world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; float t = TIME; v_calm = 1.0 - 0.65 * smoothstep(20.0, 0.0, abs(v_world.x + 57.0) - 33.0) * smoothstep(100.0, 60.0, v_world.z);
	float near = smoothstep(420.0, 120.0, length(v_world.xz - CAMERA_POSITION_WORLD.xz)); VERTEX.y += swell(v_world.xz, t) * near * v_calm; v_world.y = VERTEX.y;
}
void fragment() {
	vec2 p = v_world.xz; float t = TIME; float dist = length(v_world - CAMERA_POSITION_WORLD); float far = smoothstep(60.0, 900.0, dist);
	vec2 a = texture(wave_tex, p * 0.31 + vec2(0.035, -0.05) * t).xy - 0.5; vec2 b = texture(wave_tex, p * vec2(0.093, 0.12) + vec2(-0.016, -0.022) * t).xy - 0.5; vec2 e = texture(wave_tex, p * vec2(0.021, 0.034) + vec2(0.004, -0.008) * t).xy - 0.5;
	vec2 n = (a * mix(0.55, 0.0, smoothstep(10.0, 120.0, dist)) + b * mix(0.75, 0.25, far) + e * mix(0.5, 0.9, far)) * mix(0.55, 1.0, v_calm);
	vec3 wn = normalize(vec3(n.x, 1.0, -n.y)); float d = texture(depth_tex, SCREEN_UV).r; vec4 v = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, d, 1.0); float below = clamp((-v.z / v.w + VERTEX.z) * clamp(VIEW.y * 0.0 + abs((INV_VIEW_MATRIX * vec4(VIEW, 0.0)).y), 0.12, 1.0), 0.0, 60.0);
	float thick = 1.0 - exp(-below * 1.25); vec3 c = mix(shallow, deep, smoothstep(0.0, 3.2, below)); float gust = texture(noise_tex, p * 0.0031 + t * 0.0016).r; c *= 0.82 + 0.36 * gust;
	float fn = texture(noise_tex, p * 0.23 + n * 0.25 + t * 0.012).r; float foam = (smoothstep(0.42, 0.02, below - 0.30 * fn - 0.07 * sin(t * 0.8 + p.x * 0.35)) * smoothstep(0.38, 0.66, fn) + 0.5 * smoothstep(0.07, 0.0, below));
	float cap = smoothstep(0.74, 0.90, texture(noise_tex, p * vec2(0.05, 0.11) + vec2(0.0, -0.03) * t).g * 0.6 + gust * 0.45) * smoothstep(40.0, 160.0, dist) * v_calm * 0.35; foam = max(foam * 0.8, cap);
	ALBEDO = mix(c, vec3(0.80, 0.84, 0.85), foam); ROUGHNESS = mix(mix(0.05, 0.22, far), 0.8, foam); SPECULAR = 0.55; METALLIC = 0.0; NORMAL = normalize((VIEW_MATRIX * vec4(wn, 0.0)).xyz);
	float fres = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 5.0); ALPHA = clamp(max(thick * 0.96 + fres * 0.3, foam), 0.0, 1.0);
	BACKLIGHT = shallow * 0.12;
}
