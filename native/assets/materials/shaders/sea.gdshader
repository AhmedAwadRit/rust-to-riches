// Cold harbor water seen from the quay: three moving layers of small waves, darker toward the viewer, a little foam at nothing in particular.
shader_type spatial;
render_mode specular_schlick_ggx, diffuse_burley;
uniform sampler2D noise_tex : filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec3 deep : source_color = vec3(0.055, 0.105, 0.115);
uniform vec3 shallow : source_color = vec3(0.16, 0.24, 0.235);
varying vec3 wp;
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
float h(vec2 p) { return texture(noise_tex, p * 0.045 + TIME * vec2(0.006, 0.004)).a * 0.6 + texture(noise_tex, p * vec2(0.11, 0.21) - TIME * vec2(0.009, 0.013)).a * 0.3 + texture(noise_tex, p * vec2(0.33, 0.52) + TIME * vec2(-0.02, 0.016)).a * 0.1; }
void fragment() {
	float far = length(CAMERA_POSITION_WORLD - wp); float e = 0.12 + far * 0.004; float k = 2.2 / (1.0 + far * 0.012);
	float a = h(wp.xz); vec3 n = normalize(vec3((a - h(wp.xz + vec2(e, 0.0))) * k / e * 0.35, 1.0, (a - h(wp.xz + vec2(0.0, e))) * k / e * 0.35));
	NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz); ALBEDO = mix(deep, shallow, clamp(a * 1.4 - 0.35, 0.0, 1.0)); ROUGHNESS = mix(0.12, 0.34, clamp(far / 400.0, 0.0, 1.0)); SPECULAR = 0.5;
}
