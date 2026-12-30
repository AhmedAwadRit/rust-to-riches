// October sky over the sea, seen from the open street: the garage's sky with softer cloud. Same uniforms, colors come from town.gd.
shader_type sky;
render_mode use_half_res_pass;
uniform vec3 zenith : source_color = vec3(0.30, 0.46, 0.66);
uniform vec3 horizon : source_color = vec3(0.79, 0.85, 0.91);
uniform vec3 ground : source_color = vec3(0.24, 0.27, 0.28);
uniform vec3 cloud_lit : source_color = vec3(1.0, 0.97, 0.92);
uniform float energy = 1.0;
uniform float cover : hint_range(0.0, 1.0) = 0.42;
uniform float night : hint_range(0.0, 1.0) = 0.0;
uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable;
float n(vec2 p) { return texture(noise_tex, p).a; }
void sky() {
	float y = EYEDIR.y; float up = clamp(y, 0.0, 1.0);
	vec3 c = mix(horizon, zenith, 1.0 - pow(1.0 - up, 3.2));
	float s = max(dot(EYEDIR, LIGHT0_DIRECTION), 0.0);
	c += LIGHT0_COLOR * (pow(s, 8.0) * 0.10 + pow(s, 90.0) * 0.22) * (1.0 - night);
	if (y > 0.015) {
		// thin torn cloud, higher and finer than one layer of noise: soft edges, gray only where it is thick
		vec2 p = EYEDIR.xz / (y + 0.12) * 0.11 + vec2(0.13, 0.4); vec2 w = vec2(n(p * 0.7 + 0.11), n(p * 0.7 + 0.57)) - 0.5; p += w * 0.10;
		float d = n(p) * 0.46 + n(p * vec2(2.1, 2.9) + 0.3) * 0.27 + n(p * 6.3 + w) * 0.17 + n(p * 15.0) * 0.10;
		float k = smoothstep(1.0 - cover - 0.10, 1.0 - cover + 0.34, d) * smoothstep(0.015, 0.22, y); float thick = smoothstep(1.0 - cover + 0.10, 1.0 - cover + 0.42, d);
		float sh = (n(p + LIGHT0_DIRECTION.xz * 0.03) - n(p)) * 1.6 + 0.80 - 0.34 * thick; sh = 0.35 + 0.65 * smoothstep(0.1, 1.0, sh);
		c = mix(c, mix(horizon * 0.80, cloud_lit * 1.04, sh), k * 0.86);
	}
	if (y < 0.0) c = mix(horizon * 0.92, ground, smoothstep(0.0, -0.12, y));
	if (!AT_CUBEMAP_PASS && !AT_HALF_RES_PASS && LIGHT0_ENABLED) {
		c += LIGHT0_COLOR * smoothstep(0.99994, 0.99998, dot(EYEDIR, LIGHT0_DIRECTION)) * mix(12.0, 2.0, night);
		if (night > 0.3 && y > 0.05) { vec2 q = EYEDIR.xz / (y + 0.4) * 60.0; vec2 f = floor(q); float h = fract(sin(dot(f, vec2(12.99, 78.23))) * 43758.5); if (h > 0.985) c += vec3(0.5) * smoothstep(0.18, 0.0, length(fract(q) - 0.5)) * night * h; }
	}
	COLOR = c * energy;
}
